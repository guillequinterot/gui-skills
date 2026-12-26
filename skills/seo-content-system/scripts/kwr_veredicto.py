#!/usr/bin/env python3
"""Veredicto por keyword (ir, quiza, saltar, sin_serp) con la razón escrita, según quién posiciona en la SERP capturada.
Es un borrador para revisar: la columna revisado_por la llena una persona. No consulta ningún buscador.

  python kwr_veredicto.py keyword-serp.csv --tipo-sitio contenido --autoridad-max 30 --metrica DR \\
      --keywords limpio.csv --grupos grupos.csv --salida keyword-veredicto.csv
  python kwr_veredicto.py keyword-serp.csv --config proyecto.json --salida keyword-veredicto.csv

Parámetros del proyecto (JSON o línea de comandos; la línea de comandos manda). Vacío = ese filtro no se aplica:
  tipo_sitio            contenido | tienda | servicios            (obligatorio)
  autoridad_max_debil   autoridad hasta la que un resultado se considera débil (p. ej. la del propio sitio)
  metrica               nombre de la métrica de esa autoridad (DR, DA…); obligatoria si hay umbral
  top_n_debil           cuántas posiciones mirar buscando el débil (ventana, 5 por defecto)
  proporcion_domina     0 a 1: parte del top 10 a partir de la cual un tipo «domina» y se salta
  volumen_min           volumen mínimo, con una sola fuente de volumen
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kwr_comun as c  # noqa: E402

TIPOS_SITIO = ("contenido", "tienda", "servicios")
TIPOS_RESULTADO = ("editorial", "categoria", "producto", "fabricante", "video", "comunidad", "referencia",
                   "medio", "agregador", "herramienta", "otro")
CAMPOS = ["keyword", "volumen", "proveedor", "intencion", "formato", "veredicto", "razon", "cluster", "pilar",
          "url_destino", "revisado_por", "tipos_serp", "autoridad_mas_debil", "metrica"]
PARAMETROS = ("tipo_sitio", "autoridad_max_debil", "metrica", "top_n_debil", "proporcion_domina", "volumen_min")


def leer_parametros(ruta: str | None, por_linea: dict) -> dict:
    p: dict = {}
    if ruta:
        try:
            with open(ruta, "r", encoding="utf-8-sig") as f:
                p = json.load(f)
        except (OSError, ValueError) as exc:
            raise c.ErrorKwr(f"no puedo leer {ruta}: {exc}") from exc
        desconocidos = [k for k in p if k not in PARAMETROS and not k.startswith("_")]
        if desconocidos:
            raise c.ErrorKwr(f"{ruta}: parámetros desconocidos: {', '.join(desconocidos)}")
    p.update({k: v for k, v in por_linea.items() if v not in (None, "")})
    p = {k: (None if v in (None, "") else v) for k, v in p.items()}
    if p.get("tipo_sitio") not in TIPOS_SITIO:
        raise c.ErrorKwr(f"tipo_sitio es obligatorio: {', '.join(TIPOS_SITIO)}")
    for k in ("autoridad_max_debil", "proporcion_domina", "volumen_min", "top_n_debil"):
        if p.get(k) is not None:
            n = c.numero(p[k])
            if n is None:
                raise c.ErrorKwr(f"{k} debe ser un número, no {p[k]!r}")
            p[k] = n
    p["top_n_debil"] = int(p.get("top_n_debil") or 5)
    if p.get("autoridad_max_debil") is not None and not p.get("metrica"):
        raise c.ErrorKwr("con autoridad_max_debil hay que decir la metrica (DR, DA…): no son comparables entre sí")
    if p.get("proporcion_domina") is not None and not 0 < p["proporcion_domina"] <= 1:
        raise c.ErrorKwr("proporcion_domina va de 0 (sin incluirlo) a 1")
    return p


def juzgar(filas: list[dict], volumen: float | None, p: dict, volumen_texto: str = "") -> dict:
    """filas: resultados capturados de una keyword (kwr_comun.leer_serp)."""
    bajo_minimo = p.get("volumen_min") is not None and volumen is not None and volumen < p["volumen_min"]
    texto_volumen = f"volumen {c.fmt(volumen)} por debajo del mínimo del proyecto ({c.fmt(p.get('volumen_min'))})"
    top10 = [f for f in filas if f["posicion"] <= 10]
    res = {"formato": "", "tipos_serp": "", "autoridad_mas_debil": "", "metrica": p.get("metrica") or ""}
    if not top10:
        razon = "sin datos de SERP: no se juzga" + (f"; además, {texto_volumen}" if bajo_minimo else "")
        return {**res, "veredicto": "sin_serp", "razon": razon}

    tipos = [c.clave(f.get("tipo_resultado", "")) for f in top10]
    conteo = collections.Counter(t for t in tipos if t)
    res["tipos_serp"] = " ".join(f"{t}:{n}" for t, n in sorted(conteo.items(), key=lambda x: (-x[1], x[0])))
    if conteo:
        maximo = max(conteo.values())
        res["formato"] = "/".join(sorted(t for t, n in conteo.items() if n == maximo))
    notas = []
    if p.get("volumen_min") is not None and volumen is None and volumen_texto:
        notas.append(f"volumen «{volumen_texto}» no es un número: no se filtró")
    raros = sorted(set(conteo) - set(TIPOS_RESULTADO))
    if raros:
        notas.append("tipos fuera de la lista: " + ", ".join(raros))
    ventana = p["top_n_debil"]
    completa = len(top10) >= ventana
    clasificada = all(tipos)
    if not completa:
        notas.append(f"SERP incompleta ({len(top10)} resultado(s))")
    if not clasificada:
        notas.append("hay resultados sin clasificar")

    # --- razones para saltar
    saltar = []
    if bajo_minimo:
        saltar.append(f"{texto_volumen}")
    grupos = [("SERP de marca o navegacional", [f for f in top10 if c.es_si(f.get("es_marca"))]),
              ("dominan medios grandes o agregadores", [t for t in tipos if t in ("medio", "agregador")]),
              ("dominan comunidades (Reddit, Quora y similares)", [t for t in tipos if t == "comunidad"])]
    if p["tipo_sitio"] == "contenido":
        grupos.append(("SERP transaccional", [t for t in tipos if t in ("producto", "categoria", "fabricante")]))
        if completa and clasificada and not conteo.get("editorial"):
            saltar.append("no posiciona nada editorial")
    for texto, miembros in grupos:
        parte = len(miembros) / len(top10)
        if p.get("proporcion_domina") is not None:
            if completa and parte >= p["proporcion_domina"]:
                saltar.append(f"{texto} ({len(miembros)} de {len(top10)})")
        elif parte > 0.5:
            notas.append(f"señal sin filtrar: {texto} ({len(miembros)} de {len(top10)})")

    # --- hueco ganable
    cabeza = [f for f in top10 if f["posicion"] <= ventana]
    debiles, sin_dato, otra_metrica, medidos = [], [], 0, []
    for f in cabeza:
        autoridad = c.numero(f.get("autoridad"))
        if autoridad is None:
            sin_dato.append(f["posicion"])
        elif p.get("metrica") and c.clave(f.get("metrica", "")) != c.clave(p["metrica"]):
            otra_metrica += 1
            sin_dato.append(f["posicion"])
        else:
            medidos.append(autoridad)
            tope = p.get("autoridad_max_debil")
            if tope is not None and autoridad <= tope and not c.es_si(f.get("es_marca")):
                debiles.append((f["posicion"], autoridad))
    if otra_metrica:
        notas.append(f"{otra_metrica} resultado(s) con otra métrica, no comparados")
    if medidos and p.get("metrica"):
        res["autoridad_mas_debil"] = c.fmt(min(medidos))

    if saltar:
        veredicto, razones = "saltar", saltar
    elif p.get("autoridad_max_debil") is None:
        veredicto, razones = "quiza", ["sin umbral de autoridad configurado: decide una persona"]
    elif debiles:
        pos, aut = debiles[0]
        veredicto = "ir"
        razones = [f"resultado débil en la posición {pos} ({p['metrica']} {c.fmt(aut)} <= "
                   f"{c.fmt(p['autoridad_max_debil'])})"]
    elif sin_dato:
        veredicto = "quiza"
        razones = [f"falta autoridad comparable en la(s) posición(es) {', '.join(map(str, sin_dato))}"]
    elif not completa:
        veredicto, razones = "quiza", ["no hay capturas suficientes para afirmar que no existe hueco"]
    else:
        veredicto, razones = "quiza", [f"sin hueco ganable: ningún resultado débil en el top {ventana}"]
    return {**res, "veredicto": veredicto, "razon": "; ".join(razones + notas)}


def evaluar(serp: dict, p: dict, keywords: dict | None = None, grupos: dict | None = None) -> list[dict]:
    keywords, grupos = keywords or {}, grupos or {}
    if p.get("volumen_min") is not None:
        fuentes = {c.clave(x.get("proveedor", "")) for x in keywords.values() if x.get("volumen")} - {""}
        if len(fuentes) > 1:
            raise c.ErrorKwr("volumen_min con varias fuentes de volumen: usa una (kwr_limpiar.py --proveedor)")
    salida = []
    for k in list(keywords) + [k for k in serp if k not in keywords]:
        info = keywords.get(k, {})
        capturada = serp.get(k)
        fila = juzgar(capturada["filas"] if capturada else [], c.numero(info.get("volumen")), p, info.get("volumen", ""))
        fila.update(keyword=info.get("keyword") or capturada["keyword"], volumen=info.get("volumen", ""),
                    proveedor=info.get("proveedor", ""), intencion=info.get("intencion", ""),
                    url_destino=info.get("url_destino", ""), revisado_por="",
                    cluster=grupos.get(k, {}).get("cluster", ""), pilar=grupos.get(k, {}).get("pilar", ""))
        salida.append(fila)
    return salida


def leer_tabla(ruta: str) -> dict[str, dict]:
    campos, filas = c.leer_csv(ruta)
    col_kw = c.columna(campos, "keyword", "consulta", "query")
    if not col_kw:
        raise c.ErrorKwr(f"{ruta}: falta la columna keyword")
    col_vol = c.columna(campos, "volumen", "search_volume", "volume")
    col_prov = c.columna(campos, "proveedor", "volume_provider")
    tabla = {}
    for f in filas:
        k = c.clave(f.get(col_kw, ""))
        if k:
            tabla[k] = {**f, "keyword": c.normalizar(f[col_kw]),
                        "volumen": f.get(col_vol, "") if col_vol else "",
                        "proveedor": f.get(col_prov, "") if col_prov else ""}
    return tabla


def tiene_revision(ruta: str) -> bool:
    if ruta == "-" or not os.path.isfile(ruta):
        return False
    try:
        _, filas = c.leer_csv(ruta)
    except c.ErrorKwr:
        return False
    return any(f.get("revisado_por") for f in filas)


def main(argv=None) -> int:
    c.preparar_consola()
    ap = argparse.ArgumentParser(description="Veredicto por keyword a partir de la SERP capturada.")
    ap.add_argument("serp", help="keyword-serp.csv")
    ap.add_argument("--config", help="JSON con los parámetros del proyecto")
    ap.add_argument("--tipo-sitio", choices=TIPOS_SITIO)
    ap.add_argument("--autoridad-max", dest="autoridad_max_debil")
    ap.add_argument("--metrica")
    ap.add_argument("--top-debil", dest="top_n_debil")
    ap.add_argument("--proporcion-domina")
    ap.add_argument("--volumen-min")
    ap.add_argument("--keywords", help="CSV de candidatas (keyword, volumen, proveedor, intencion, url_destino)")
    ap.add_argument("--grupos", help="salida de kwr_serp_agrupar.py")
    ap.add_argument("--pais")
    ap.add_argument("--salida", default="-")
    ap.add_argument("--forzar", action="store_true", help="sobrescribe aunque la salida ya tenga revisión humana")
    a = ap.parse_args(argv)
    try:
        p = leer_parametros(a.config, {k: getattr(a, k) for k in PARAMETROS})
        if tiene_revision(a.salida) and not a.forzar:
            raise c.ErrorKwr(f"{a.salida} tiene filas en revisado_por; elige otra salida o usa --forzar")
        filas = evaluar(c.leer_serp(a.serp, a.pais), p,
                        leer_tabla(a.keywords) if a.keywords else None,
                        leer_tabla(a.grupos) if a.grupos else None)
        c.escribir_csv(a.salida, CAMPOS, filas)
    except c.ErrorKwr as exc:
        c.aviso(f"ERROR: {exc}")
        return 2
    total = collections.Counter(f["veredicto"] for f in filas)
    c.aviso(f"{len(filas)} keywords: " + ", ".join(f"{k} {total[k]}" for k in ("ir", "quiza", "saltar", "sin_serp"))
            + ". Borrador: falta que una persona lo revise.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
