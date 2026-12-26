#!/usr/bin/env python3
"""¿Una página o dos? Cuenta las URL comunes del top 10 entre keywords y agrupa cada una contra un pilar.
Cada keyword se compara SOLO con los pilares: si A~B y B~C pero A no se parece a C, no acaban juntas por encadenamiento.

  python kwr_serp_agrupar.py keyword-serp.csv --grupos grupos.csv --pares pares.csv --volumenes limpio.csv
  decisión por URL comunes: >= --unir-desde (3) unir · <= --separar-hasta (1) separar · en medio, decide una persona.

El orden para elegir pilares es: los de --pilares, luego el término más genérico (menos palabras con significado)
y, a igualdad, el de más volumen. Los datos de SERP llegan de una exportación, un conector autorizado o captura manual:
este script no consulta ningún buscador.

Solo agrupa SERP con procedencia (motor, metodo, localizacion_verificada=si, pais). Las demás quedan sin_verificar y
sus parejas salen en --pares como pista_sin_verificar.
"""
from __future__ import annotations

import argparse
import itertools
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kwr_comun as c  # noqa: E402

CAMPOS_PARES = ["keyword_a", "keyword_b", "urls_comunes", "decision", "urls"]
CAMPOS_GRUPOS = ["keyword", "cluster", "pilar", "decision", "urls_comunes_con_pilar", "revisar_con",
                 "urls_comunes_revisar", "volumen", "nota"]


def leer_volumenes(ruta: str) -> tuple[dict[str, float], dict[str, str]]:
    campos, filas = c.leer_csv(ruta)
    col_kw = c.columna(campos, "keyword", "consulta", "query")
    col_vol = c.columna(campos, "volumen", "search_volume", "volume")
    if not col_kw:
        raise c.ErrorKwr(f"{ruta}: falta la columna keyword")
    col_prov = c.columna(campos, "proveedor", "volume_provider")
    unicas = c.fusionar_duplicados(ruta, filas, col_kw, col_vol, col_prov)
    if col_prov and col_vol and len({c.clave(f.get(col_prov, "")) for f in filas if f.get(col_vol)} - {""}) > 1:
        raise c.ErrorKwr(f"{ruta}: mezcla fuentes de volumen; límpialo antes con kwr_limpiar.py --proveedor")
    volumen, nombres = {}, {}
    for k, f in unicas.items():
        nombres[k] = c.normalizar(f[col_kw])
        if f.get("conflicto"):
            c.aviso(f"AVISO_CONFLICTO: «{nombres[k]}»: {f['conflicto']}. Revisa el pilar de su grupo.")
        n = c.numero(f.get(col_vol, "")) if col_vol else None
        if n is not None:
            volumen[k] = n
    return volumen, nombres


def agrupar(serp, volumen=None, nombres=None, forzados=(), unir_desde=3, separar_hasta=1, top=10, motor="google"):
    if not 0 <= separar_hasta < unir_desde:
        raise c.ErrorKwr("se necesita 0 <= --separar-hasta < --unir-desde")
    volumen, nombres = volumen or {}, nombres or {}
    nombre = {k: v["keyword"] for k, v in serp.items()}
    for k, v in nombres.items():
        nombre.setdefault(k, v)
    urls = {k: {f["url_norm"] for f in serp[k]["filas"] if f["posicion"] <= top} if k in serp else set() for k in nombre}
    sin_verificar = {k: m for k in serp if (m := c.serp_sin_verificar(serp[k]["filas"], motor))}

    pares = []
    for a, b in itertools.combinations(sorted(k for k in urls if urls[k]), 2):
        comunes = urls[a] & urls[b]
        n = len(comunes)
        decision = "unir" if n >= unir_desde else "separar" if n <= separar_hasta else "revisar"
        if a in sin_verificar or b in sin_verificar:
            decision = "pista_sin_verificar"
        pares.append({"keyword_a": nombre[a], "keyword_b": nombre[b], "urls_comunes": n,
                      "decision": decision, "urls": " ".join(sorted(comunes))})
    pares.sort(key=lambda p: (-p["urls_comunes"], p["keyword_a"], p["keyword_b"]))

    forzados = [c.clave(x) for x in forzados]
    faltan = [x for x in forzados if x not in urls or not urls[x] or x in sin_verificar]
    if faltan:
        raise c.ErrorKwr("pilares forzados sin SERP verificada: " + ", ".join(faltan))
    orden = sorted(nombre, key=lambda k: (forzados.index(k) if k in forzados else len(forzados),
                                          len(c.palabras_significativas(nombre[k])), -volumen.get(k, 0), nombre[k]))
    pilares: list[str] = []
    grupos = []
    for k in orden:
        fila = {"keyword": nombre[k], "volumen": c.fmt(volumen.get(k)), "nota": "", "revisar_con": "",
                "urls_comunes_revisar": "", "urls_comunes_con_pilar": ""}
        if not urls[k]:
            grupos.append({**fila, "cluster": "", "pilar": "", "decision": "sin_serp",
                           "nota": "sin resultados capturados: no se agrupa"})
            continue
        if k in sin_verificar:
            grupos.append({**fila, "cluster": "", "pilar": "", "decision": "sin_verificar",
                           "nota": f"SERP no verificada ({sin_verificar[k]}): no se agrupa; ver las parejas como pista"})
            continue
        mejor, n = None, 0
        for p in pilares:
            comunes = len(urls[k] & urls[p])
            if comunes > n:
                mejor, n = p, comunes
        if mejor and n >= unir_desde and k not in forzados:
            if len(c.palabras_significativas(nombre[k])) > len(c.palabras_significativas(nombre[mejor])):
                fila["nota"] = "frase más larga con la misma SERP: no es más fácil ni pide URL propia"
            grupos.append({**fila, "cluster": pilares.index(mejor) + 1, "pilar": nombre[mejor],
                           "decision": "unir", "urls_comunes_con_pilar": n})
            continue
        if mejor and n > separar_hasta:
            fila.update(revisar_con=nombre[mejor], urls_comunes_revisar=n,
                        nota="solapamiento intermedio: lo decide una persona")
        pilares.append(k)
        grupos.append({**fila, "cluster": len(pilares), "pilar": nombre[k], "decision": "pilar"})
    grupos.sort(key=lambda g: (g["cluster"] == "", g["cluster"] or 0, g["decision"] != "pilar", g["keyword"]))
    return pares, grupos


def main(argv=None) -> int:
    c.preparar_consola()
    ap = argparse.ArgumentParser(description="Agrupa keywords por URL comunes del top 10.")
    ap.add_argument("serp", help="keyword-serp.csv")
    ap.add_argument("--grupos", default="-")
    ap.add_argument("--pares")
    ap.add_argument("--volumenes", help="CSV keyword,volumen (una sola fuente)")
    ap.add_argument("--pilares", help="archivo con los pilares que decidió una persona")
    ap.add_argument("--pais")
    ap.add_argument("--unir-desde", type=int, default=3)
    ap.add_argument("--separar-hasta", type=int, default=1)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--motor", default="google", help="buscador que estudia el proyecto")
    a = ap.parse_args(argv)
    try:
        serp = c.leer_serp(a.serp, a.pais)
        volumen, nombres = leer_volumenes(a.volumenes) if a.volumenes else ({}, {})
        incompletas = [v["keyword"] for v in serp.values()
                       if v["filas"] and not set(range(1, a.top + 1)) <= {f["posicion"] for f in v["filas"]}]
        if incompletas:
            c.aviso(f"AVISO_SERP_INCOMPLETA: {len(incompletas)} keyword(s) sin las posiciones 1 a {a.top} "
                    f"({', '.join(incompletas)}): un «separar» puede deberse a lo que falta.")
        pares, grupos = agrupar(serp, volumen, nombres, c.leer_lista(a.pilares) if a.pilares else [],
                                a.unir_desde, a.separar_hasta, a.top, a.motor)
        c.escribir_csv(a.grupos, CAMPOS_GRUPOS, grupos)
        if a.pares:
            c.escribir_csv(a.pares, CAMPOS_PARES, pares)
    except c.ErrorKwr as exc:
        c.aviso(f"ERROR: {exc}")
        return 2
    sin_verificar = [g["keyword"] for g in grupos if g["decision"] == "sin_verificar"]
    if sin_verificar:
        c.aviso(f"AVISO_SERP_SIN_VERIFICAR: {len(sin_verificar)} keyword(s) sin agrupar porque su SERP no declara motor, "
                "método, país y localizacion_verificada=si.")
    n_clusters = len({g["cluster"] for g in grupos if g["cluster"] != ""})
    c.aviso(f"{len(grupos)} keywords en {n_clusters} grupo(s); "
            f"{sum(1 for g in grupos if g['revisar_con'])} por decidir a mano, "
            f"{sum(1 for g in grupos if g['decision'] == 'sin_serp')} sin SERP.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
