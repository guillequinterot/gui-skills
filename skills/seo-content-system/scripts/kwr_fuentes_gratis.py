#!/usr/bin/env python3
"""Dos fuentes abiertas, sin clave ni cuenta: el RSS de tendencias de Google Trends y la API Pageviews de Wikimedia.
No raspa buscadores ni usa autocompletados. Ninguna de las dos da volumen de búsquedas:
  tendencias -> lo que está en auge HOY en un país, con tráfico aproximado (actualidad, no demanda estable)
  vistas     -> visitas mensuales a un artículo de Wikipedia (proxy temático, sin desglose por país)

  python kwr_fuentes_gratis.py tendencias --geo CO --salida tendencias.csv
  python kwr_fuentes_gratis.py vistas --articulo "Impermeabilización" --desde 2026-01 --hasta 2026-11
  Con --desde-archivo se procesa una respuesta guardada, sin red.

El User-Agent es genérico y sin datos personales; las peticiones van de una en una y con pausa (Wikimedia limita más
a los clientes que no dejan contacto). Si la fuente responde 429, se informa y no se reintenta.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kwr_comun as c  # noqa: E402

AGENTE = "kwr-fuentes-gratis/1.0 (script de investigacion de keywords; uso puntual y de bajo volumen)"
PAUSA_SEGUNDOS = 6.5  # menos de 10 peticiones por minuto
RSS = "https://trends.google.com/trending/rss"
PAGEVIEWS = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article"
NS = "{https://trends.google.com/trending/rss}"
CAMPOS_TENDENCIAS = ["termino", "trafico_aproximado", "fecha_publicacion", "noticias", "geo", "fuente", "consultado"]
CAMPOS_VISTAS = ["articulo", "proyecto", "mes", "vistas", "fuente", "consultado"]


def pedir(url: str) -> bytes:
    peticion = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    try:
        with urllib.request.urlopen(peticion, timeout=30) as r:
            return r.read()
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            espera = exc.headers.get("Retry-After", "un rato")
            raise c.ErrorKwr(f"la fuente limitó las peticiones (429); espera {espera} antes de volver") from exc
        if exc.code == 404:
            raise c.ErrorKwr("404: no hay datos (revisa el título exacto del artículo, el proyecto y las fechas)") from exc
        raise c.ErrorKwr(f"la fuente respondió {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise c.ErrorKwr(f"sin conexión con la fuente: {getattr(exc, 'reason', exc)}") from exc


def leer_tendencias(xml: bytes, geo: str, consultado: str) -> list[dict]:
    if b"<!DOCTYPE" in xml[:2000] or b"<!ENTITY" in xml:
        raise c.ErrorKwr("el XML declara DTD o entidades: no se procesa")
    try:
        raiz = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise c.ErrorKwr(f"la respuesta no es XML válido: {exc}") from exc
    filas = []
    for item in raiz.iter("item"):
        noticias = [t.text.strip() for t in item.iter(NS + "news_item_title") if t.text]
        filas.append({"termino": (item.findtext("title") or "").strip(),
                      "trafico_aproximado": (item.findtext(NS + "approx_traffic") or "").strip(),
                      "fecha_publicacion": (item.findtext("pubDate") or "").strip(),
                      "noticias": " | ".join(noticias), "geo": geo,
                      "fuente": "Google Trends RSS (aproximado, no es volumen de búsqueda)", "consultado": consultado})
    return filas


def leer_vistas(cuerpo: bytes, consultado: str) -> list[dict]:
    try:
        items = json.loads(cuerpo.decode("utf-8"))["items"]
        return [{"articulo": i["article"], "proyecto": i["project"], "mes": f"{i['timestamp'][:4]}-{i['timestamp'][4:6]}",
                 "vistas": i["views"], "fuente": "Wikimedia Pageviews (visitas al artículo, no búsquedas; sin país)",
                 "consultado": consultado} for i in items]
    except (ValueError, KeyError, TypeError) as exc:
        raise c.ErrorKwr(f"la respuesta de Pageviews no tiene la forma esperada: {exc!r}") from exc


def mes(texto: str) -> datetime.date:
    m = re.fullmatch(r"(\d{4})-?(\d{2})", texto or "")
    if not m or not 1 <= int(m.group(2)) <= 12:
        raise c.ErrorKwr(f"mes no válido {texto!r} (usa AAAA-MM)")
    return datetime.date(int(m.group(1)), int(m.group(2)), 1)


def url_vistas(articulo: str, proyecto: str, desde: str, hasta: str) -> str:
    if not re.fullmatch(r"[a-z-]{2,12}\.wikipedia", proyecto):
        raise c.ErrorKwr(f"proyecto no válido {proyecto!r} (p. ej. es.wikipedia)")
    inicio, fin = mes(desde), mes(hasta)
    if inicio > fin:
        raise c.ErrorKwr("--desde es posterior a --hasta")
    ultimo = (fin.replace(day=28) + datetime.timedelta(days=4)).replace(day=1) - datetime.timedelta(days=1)
    titulo = urllib.parse.quote(articulo.strip().replace(" ", "_"), safe="")
    return f"{PAGEVIEWS}/{proyecto}/all-access/user/{titulo}/monthly/{inicio:%Y%m%d}00/{ultimo:%Y%m%d}00"


def main(argv=None) -> int:
    c.preparar_consola()
    hoy = datetime.date.today()
    mes_pasado = hoy.replace(day=1) - datetime.timedelta(days=1)
    ap = argparse.ArgumentParser(description="Tendencias (Google Trends RSS) y vistas (Wikimedia), sin clave.")
    sub = ap.add_subparsers(dest="orden", required=True)
    t = sub.add_parser("tendencias")
    t.add_argument("--geo", default="CO", help="país ISO de dos letras")
    v = sub.add_parser("vistas")
    v.add_argument("--articulo", action="append", default=[], help="título del artículo; se puede repetir")
    v.add_argument("--proyecto", default="es.wikipedia")
    v.add_argument("--desde", default=f"{mes_pasado.year - 1}-{mes_pasado.month:02d}")
    v.add_argument("--hasta", default=f"{mes_pasado:%Y-%m}")
    for p in (t, v):
        p.add_argument("--salida", default="-")
        p.add_argument("--desde-archivo", help="procesa una respuesta guardada, sin red")
    a = ap.parse_args(argv)
    consultado = hoy.isoformat()
    try:
        cuerpo = None
        if a.desde_archivo:
            try:
                with open(a.desde_archivo, "rb") as f:
                    cuerpo = f.read()
            except OSError as exc:
                raise c.ErrorKwr(f"no puedo leer {a.desde_archivo}: {exc.strerror}") from exc
        if a.orden == "tendencias":
            geo = a.geo.upper()
            if not re.fullmatch(r"[A-Z]{2}", geo):
                raise c.ErrorKwr("--geo es un código de país de dos letras")
            if cuerpo is None:
                cuerpo = pedir(f"{RSS}?geo={geo}")
            filas, campos = leer_tendencias(cuerpo, geo, consultado), CAMPOS_TENDENCIAS
        else:
            campos, filas = CAMPOS_VISTAS, []
            if cuerpo is not None:
                filas = leer_vistas(cuerpo, consultado)
            else:
                if not a.articulo:
                    raise c.ErrorKwr("falta --articulo")
                urls = [url_vistas(x, a.proyecto, a.desde, a.hasta) for x in a.articulo]
                for i, url in enumerate(urls):
                    if i:
                        time.sleep(PAUSA_SEGUNDOS)
                    try:
                        filas += leer_vistas(pedir(url), consultado)
                    except c.ErrorKwr as exc:
                        raise c.ErrorKwr(f"«{a.articulo[i]}»: {exc}") from exc
        c.escribir_csv(a.salida, campos, filas)
    except c.ErrorKwr as exc:
        c.aviso(f"ERROR: {exc}")
        return 2
    c.aviso(f"{len(filas)} fila(s). Ninguna de estas cifras es volumen de búsquedas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
