#!/usr/bin/env python3
"""Veredicto por keyword (ir, quiza, saltar, sin_serp) con la razón escrita, según quién posiciona en la SERP capturada.
Es un borrador para revisar: la columna revisado_por la llena una persona. No consulta ningún buscador.

Solo juzga SERP con procedencia: columnas motor, metodo, localizacion_verificada=si y pais. Sin ellas los resultados
son una pista (quiza, sin ranking, formato ni autoridad). lectura_provisional la escribe quien revisa (aquí o en
--keywords) y nunca cambia el veredicto.

  python kwr_veredicto.py keyword-serp.csv --tipo-sitio contenido --autoridad-max 30 --metrica DR \\
      --keywords limpio.csv --grupos grupos.csv --salida keyword-veredicto.csv
  python kwr_veredicto.py keyword-serp.csv --config proyecto.json --salida keyword-veredicto.csv

Parámetros del proyecto (JSON o línea de comandos; la línea de comandos manda). Vacío = ese filtro no se aplica:
  tipo_sitio            contenido | tienda | servicios            (obligatorio)
  autoridad_max_debil   autoridad hasta la que un resultado se considera débil (p. ej. la del propio sitio)
  metrica               nombre de la métrica de esa autoridad (DR, DA…); obligatoria si hay umbral
  top_n_debil           cuántas posiciones mirar buscando el débil (ventana, 5 por defecto)
  proporcion_domina     0 a 1: parte del top 10 a partir de la cual un tipo «domina» y se salta
  saltar_sin_editorial  si | no: en un sitio de contenido, saltar cuando no posiciona nada editorial
  volumen_min           volumen mínimo, con una sola fuente de volumen
  motor                 buscador que estudia el proyecto (google por defecto)

Con datos parciales (posiciones sin capturar o sin clasificar, o sin volumen cuando hay mínimo) el veredicto no pasa de
quiza y dice qué falta. Las afirmaciones sobre el top 10 exigen las posiciones 1 a 10; el hueco, de la 1 a top_n_debil.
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
TIPOS_RESULTADO = ("editorial", "categoria", "producto", "fabricante", "servicio", "video", "comunidad",
                   "referencia", "medio", "agregador", "herramienta", "otro")
CAMPOS = ["keyword", "volumen", "proveedor", "intencion", "formato", "veredicto", "razon", "cluster", "pilar",
          "url_destino", "lectura_provisional", "revisado_por", "tipos_serp", "autoridad_mas_debil", "metrica",
          "serp_calidad", "serp_fuente", "evidencia", "limitaciones"]
def proporcion(valor):
    """Proporción entre 0 y 1: el punto o la coma es decimal («0.625», «0,625»), nunca separador de miles."""
    s = str(valor if valor is not None else "").strip().replace(" ", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


PARAMETROS = ("tipo_sitio", "autoridad_max_debil", "metrica", "top_n_debil", "proporcion_domina",
              "saltar_sin_editorial", "volumen_min", "motor")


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
            n = proporcion(p[k]) if k == "proporcion_domina" else c.numero(p[k])
            if n is None:
                raise c.ErrorKwr(f"{k} debe ser un número, no {p[k]!r}")
            p[k] = n
    top = p.get("top_n_debil")
    if top is not None and (top != int(top) or not 1 <= top <= 10):
        raise c.ErrorKwr("top_n_debil es un entero de 1 a 10")
    p["top_n_debil"] = int(top or 5)
    p["motor"] = p.get("motor") or "google"
    if p.get("saltar_sin_editorial") is not None:
        texto = c.clave(str(p["saltar_sin_editorial"]))
        if texto not in ("si", "s", "1", "true", "yes", "x", "no", "n", "0", "false"):
            raise c.ErrorKwr("saltar_sin_editorial es si o no")
        p["saltar_sin_editorial"] = c.es_si(texto)
    if p.get("autoridad_max_debil") is not None and not p.get("metrica"):
        raise c.ErrorKwr("con autoridad_max_debil hay que decir la metrica (DR, DA…): no son comparables entre sí")
    if p.get("proporcion_domina") is not None and not 0 < p["proporcion_domina"] <= 1:
        raise c.ErrorKwr("proporcion_domina va de 0 (sin incluirlo) a 1")
    return p


def faltantes(posiciones: set, hasta: int) -> list[int]:
    return [i for i in range(1, hasta + 1) if i not in posiciones]


def enumerar(numeros: list[int]) -> str:
    return ", ".join(map(str, numeros))


def juzgar(filas: list[dict], volumen: float | None, p: dict, volumen_texto: str = "", conflicto: str = "") -> dict:
    """filas: resultados capturados de una keyword (kwr_comun.leer_serp)."""
    posiciones = [f["posicion"] for f in filas]
    if any(type(x) is not int or x < 1 for x in posiciones) or len(set(posiciones)) != len(posiciones):
        raise c.ErrorKwr(f"posiciones de la SERP repetidas o que no son enteros desde 1: {posiciones}")
    if conflicto:
        volumen = None
    bajo_minimo = p.get("volumen_min") is not None and volumen is not None and volumen < p["volumen_min"]
    texto_volumen = f"volumen {c.fmt(volumen)} por debajo del mínimo del proyecto ({c.fmt(p.get('volumen_min'))})"
    top10 = sorted((f for f in filas if f["posicion"] <= 10), key=lambda f: f["posicion"])
    res = {"formato": "", "tipos_serp": "", "autoridad_mas_debil": "", "metrica": p.get("metrica") or "",
           "serp_calidad": "", "limitaciones": ""}
    if not top10:
        razon = "sin datos de SERP: no se juzga" + (f"; además, {texto_volumen}" if bajo_minimo else "")
        return {**res, "veredicto": "sin_serp", "razon": razon, "limitaciones": "sin SERP capturada"}

    ventana = p["top_n_debil"]
    capturadas = {f["posicion"] for f in top10}
    faltan_top, faltan_ventana = faltantes(capturadas, 10), faltantes(capturadas, ventana)
    tipos = [c.clave(f.get("tipo_resultado", "")) for f in top10]
    sin_clasificar = [f["posicion"] for f, t in zip(top10, tipos) if not t]
    top_completo = not faltan_top
    conteo = collections.Counter(t for t in tipos if t)
    res["tipos_serp"] = " ".join(f"{t}:{n}" for t, n in sorted(conteo.items(), key=lambda x: (-x[1], x[0])))
    sin_verificar = c.serp_sin_verificar(top10, p.get("motor") or "google")
    if sin_verificar:  # ni ranking, ni formato, ni hueco, ni descarte por SERP: solo queda el volumen
        razones = [texto_volumen] if bajo_minimo else []
        razones.append(f"SERP no verificada ({sin_verificar}): es una pista, no un ranking")
        return {**res, "serp_calidad": "no_verificada", "veredicto": "saltar" if bajo_minimo else "quiza",
                "razon": "; ".join(razones), "limitaciones": f"SERP no verificada: {sin_verificar}"}
    res["serp_calidad"] = "verificada"
    if conteo and top_completo and not sin_clasificar:
        maximo = max(conteo.values())
        res["formato"] = "/".join(sorted(t for t, n in conteo.items() if n == maximo))

    notas = []
    if p.get("volumen_min") is not None and conflicto:
        notas.append(f"volumen en conflicto ({conflicto}): no se filtró")
    elif p.get("volumen_min") is not None and volumen is None and volumen_texto:
        notas.append(f"volumen «{volumen_texto}» no es un número: no se filtró")
    raros = sorted(set(conteo) - set(TIPOS_RESULTADO))
    if raros:
        notas.append("tipos fuera de la lista: " + ", ".join(raros))
    if faltan_top:
        notas.append(f"SERP incompleta: faltan las posiciones {enumerar(faltan_top)} del top 10")
    if sin_clasificar:
        notas.append("hay resultados sin clasificar")

    # --- datos que una regla configurada necesita y no están: el veredicto no pasa de quiza
    regla_editorial = p["tipo_sitio"] == "contenido" and bool(p.get("saltar_sin_editorial"))
    reglas_top = p.get("proporcion_domina") is not None or regla_editorial
    falta = []
    if reglas_top and faltan_top:
        falta.append(f"capturar las posiciones {enumerar(faltan_top)}")
    elif p.get("autoridad_max_debil") is not None and faltan_ventana:
        falta.append(f"capturar las posiciones {enumerar(faltan_ventana)}")
    if reglas_top and sin_clasificar:
        falta.append(f"clasificar las posiciones {enumerar(sin_clasificar)}")
    if p.get("volumen_min") is not None and volumen is None:
        falta.append("un volumen comparable para aplicar el mínimo")

    # --- razones para saltar: solo de parámetros configurados y con la evidencia completa
    saltar = [texto_volumen] if bajo_minimo else []
    evidencia = top_completo and not sin_clasificar
    grupos = [("SERP de marca o navegacional", [f for f in top10 if c.es_si(f.get("es_marca"))]),
              ("dominan medios grandes o agregadores", [t for t in tipos if t in ("medio", "agregador")]),
              ("dominan comunidades (Reddit, Quora y similares)", [t for t in tipos if t == "comunidad"])]
    if p["tipo_sitio"] == "contenido":
        grupos.append(("SERP transaccional", [t for t in tipos if t in ("producto", "categoria", "fabricante")]))
    for texto, miembros in grupos:
        parte = len(miembros) / 10
        if p.get("proporcion_domina") is not None:
            if evidencia and parte >= p["proporcion_domina"]:
                saltar.append(f"{texto} ({len(miembros)} de 10)")
        elif top_completo and parte > 0.5:
            notas.append(f"señal sin filtrar: {texto} ({len(miembros)} de 10)")
    if p["tipo_sitio"] == "contenido" and evidencia and not conteo.get("editorial"):
        if regla_editorial:
            saltar.append("no posiciona nada editorial")
        else:
            notas.append("señal sin filtrar: no posiciona nada editorial")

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

    hueco = ""
    if debiles:
        pos, aut = debiles[0]
        hueco = (f"resultado débil en la posición {pos} ({p['metrica']} {c.fmt(aut)} <= "
                 f"{c.fmt(p['autoridad_max_debil'])})")
    if saltar:
        veredicto, razones = "saltar", saltar
    elif p.get("autoridad_max_debil") is None:
        veredicto, razones = "quiza", ["sin umbral de autoridad configurado: decide una persona"]
    elif hueco:
        veredicto, razones = ("quiza" if falta else "ir"), [hueco]
    elif sin_dato:
        veredicto = "quiza"
        razones = [f"falta autoridad comparable en la(s) posición(es) {enumerar(sin_dato)}"]
    elif faltan_ventana:
        veredicto, razones = "quiza", ["no hay capturas suficientes para afirmar que no existe hueco"]
    else:
        veredicto, razones = "quiza", [f"sin hueco ganable: ningún resultado débil en el top {ventana}"]
    if veredicto == "quiza" and falta:
        razones.append("datos parciales, falta " + "; ".join(falta))
    limites = list(notas)
    if p.get("autoridad_max_debil") is None:
        limites.append("sin umbral de autoridad")
    elif sin_dato:
        limites.append(f"sin autoridad comparable en la(s) posición(es) {enumerar(sin_dato)}")
    if falta:
        limites.append("falta " + "; ".join(falta))
    return {**res, "veredicto": veredicto, "razon": "; ".join(razones + notas), "limitaciones": "; ".join(limites)}


def sin_repetir(partes: list[str]) -> str:
    """Une textos separados por «; » una sola vez: reusar una salida como --keywords no los acumula."""
    return "; ".join(dict.fromkeys(x for p in partes if p for x in p.split("; ")))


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
        fila = juzgar(capturada["filas"] if capturada else [], c.numero(info.get("volumen")), p,
                      info.get("volumen", ""), info.get("conflicto", ""))
        evidencia = [info["evidencia"]] if info.get("evidencia") else []
        fuente = ""
        if capturada and capturada["filas"]:
            filas = capturada["filas"]
            fuente = " + ".join(sorted({f"{f.get('motor') or '?'}/{f.get('metodo') or '?'}" for f in filas}))
            evidencia.append(f"SERP {fuente}, {capturada['pais'] or 'sin país'}, "
                             f"{capturada['fecha'] or 'sin fecha'}, {len(filas)} resultado(s)")
        fila.update(serp_fuente=fuente, evidencia=sin_repetir(evidencia),
                    limitaciones=sin_repetir([info.get("limitaciones"), fila["limitaciones"],
                                              "" if info.get("volumen") else "sin volumen"]),
                    lectura_provisional=info.get("lectura_provisional", ""))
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
    otras = tuple(x for x in ("intencion", "url_destino", "cluster", "pilar", "lectura_provisional", "evidencia",
                              "limitaciones") if x in campos)
    unicas = c.fusionar_duplicados(ruta, filas, col_kw, col_vol, col_prov, otras)
    return {k: {**f, "keyword": c.normalizar(f[col_kw]),
                "volumen": f.get(col_vol, "") if col_vol else "",
                "proveedor": f.get(col_prov, "") if col_prov else ""}
            for k, f in unicas.items()}


def tiene_revision(ruta: str, lecturas: dict | None = None) -> bool:
    """Si la salida existe y no se puede leer, no se sabe si alguien la revisó: tampoco se pisa.
    Cuenta como revisión un revisado_por o una lectura_provisional que la nueva corrida no traiga igual."""
    if ruta == "-" or not os.path.isfile(ruta) or os.path.getsize(ruta) == 0:
        return False
    try:
        _, filas = c.leer_csv(ruta)
    except c.ErrorKwr as exc:
        raise c.ErrorKwr(f"no puedo comprobar si la salida ya tiene revisión ({exc}); "
                         "elige otra salida o usa --forzar") from exc
    lecturas = lecturas or {}
    return any(f.get("revisado_por") or (f.get("lectura_provisional")
               and lecturas.get(c.clave(f.get("keyword", ""))) != f["lectura_provisional"]) for f in filas)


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
    ap.add_argument("--saltar-sin-editorial", choices=("si", "no"))
    ap.add_argument("--volumen-min")
    ap.add_argument("--motor", help="buscador que estudia el proyecto (google por defecto)")
    ap.add_argument("--keywords", help="CSV de candidatas (keyword, volumen, proveedor, intencion, url_destino)")
    ap.add_argument("--grupos", help="salida de kwr_serp_agrupar.py")
    ap.add_argument("--pais")
    ap.add_argument("--salida", default="-")
    ap.add_argument("--forzar", action="store_true", help="sobrescribe aunque la salida ya tenga revisión humana")
    a = ap.parse_args(argv)
    try:
        p = leer_parametros(a.config, {k: getattr(a, k) for k in PARAMETROS})
        filas = evaluar(c.leer_serp(a.serp, a.pais), p,
                        leer_tabla(a.keywords) if a.keywords else None,
                        leer_tabla(a.grupos) if a.grupos else None)
        lecturas = {c.clave(f["keyword"]): f["lectura_provisional"] for f in filas}
        if not a.forzar and tiene_revision(a.salida, lecturas):
            raise c.ErrorKwr(f"{a.salida} tiene filas en revisado_por o lectura_provisional; elige otra salida "
                             "o usa --forzar")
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
