#!/usr/bin/env python3
"""Limpia una lista cruda de keywords sin borrar nada en silencio: cada descarte queda en otro CSV con su motivo.
Nunca suma volúmenes (las fuentes pueden agrupar ya las variantes) y avisa si hay más de un proveedor de volumen.
Si una keyword repetida trae volumen de proveedores distintos, se detiene. Si el proveedor es el mismo y la cifra no,
conserva una, la marca en la columna conflicto y la decide una persona.

  python kwr_limpiar.py crudo.csv --salida limpio.csv --descartadas descartadas.csv \\
      --negativas negativas.txt --marcas marcas.txt --descartes juicio.csv --proveedor keyword-planner

Entrada: columna keyword (o consulta, query); opcionales volumen/search_volume y proveedor/volume_provider.
--descartes: CSV keyword,motivo con el juicio de relevancia hecho por una persona o por la IA (homónimos, fuera de tema).
"""
from __future__ import annotations

import argparse
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kwr_comun as c  # noqa: E402

ALIAS_KW = ("keyword", "consulta", "query", "keyword_original")
ALIAS_VOL = ("volumen", "search_volume", "volume")
ALIAS_PROV = ("proveedor", "volume_provider")


def contiene(texto_clave: str, terminos: list[str]) -> str | None:
    """Coincidencia por palabra o frase completa, sin tildes."""
    marco = f" {texto_clave} "
    return next((t for t in terminos if c.clave(t) and f" {c.clave(t)} " in marco), None)


def limpiar(campos, filas, negativas=(), marcas=(), descartes=None, proveedor=None):
    col_kw = c.columna(campos, *ALIAS_KW)
    if not col_kw:
        raise c.ErrorKwr("falta la columna keyword (o consulta, query)")
    col_vol, col_prov = c.columna(campos, *ALIAS_VOL), c.columna(campos, *ALIAS_PROV)
    descartes = descartes or {}
    if proveedor and col_vol and not col_prov:
        raise c.ErrorKwr("--proveedor necesita una columna proveedor (o volume_provider) que diga de dónde sale cada volumen")
    propias = (col_kw, col_vol, col_prov, "keyword_original", "volumen_otra_fuente", "conflicto")
    extra = [x for x in campos if x not in propias]
    descartadas, vivas, lineas = [], {}, {}

    for n, fila in enumerate(filas):
        original = fila.get(col_kw, "")
        fila_out = {x: fila.get(x, "") for x in extra}
        fila_out.update(keyword=c.normalizar(original), keyword_original=original,
                        volumen=fila.get(col_vol, "") if col_vol else "",
                        proveedor=fila.get(col_prov, "") if col_prov else "",
                        volumen_otra_fuente=fila.get("volumen_otra_fuente", ""),
                        conflicto=fila.get("conflicto", ""))
        if proveedor and fila_out["volumen"] and c.clave(fila_out["proveedor"]) != c.clave(proveedor):
            fila_out["volumen_otra_fuente"] = f"{fila_out['proveedor'] or 'sin proveedor'}: {fila_out['volumen']}"
            fila_out["volumen"] = fila_out["proveedor"] = ""
        k = c.clave(original)
        motivo = None
        if not k:
            motivo = "vacía o solo signos"
        elif k in descartes:
            motivo = f"juicio de relevancia: {descartes[k]}"
        elif (t := contiene(k, list(marcas))):
            motivo = f"marca de competidor: {t}"
        elif (t := contiene(k, list(negativas))):
            motivo = f"término negativo: {t}"
        if motivo:
            descartadas.append({**fila_out, "motivo": motivo})
        else:
            vivas.setdefault(k, []).append((n, fila_out))
            lineas[n] = getattr(fila, "linea", 0) or n + 2

    limpias = []
    for grupo in vivas.values():
        # representante: la que trae volumen; a igualdad, la mejor escrita (más tildes); a igualdad, la primera
        orden = sorted(grupo, key=lambda x: (not x[1]["volumen"], -sum(ord(ch) > 127 for ch in x[1]["keyword"]), x[0]))
        _, rep = orden[0]
        con_volumen = [(n, f) for n, f in grupo if f["volumen"]]
        detalle = " / ".join(f"{f['volumen']} de {f['proveedor'] or 'sin proveedor'} (línea {lineas[n]})"
                             for n, f in con_volumen)
        if len({c.clave(f["proveedor"]) for _, f in con_volumen}) > 1:
            raise c.ErrorKwr(f"«{rep['keyword']}» está repetida con volumen de proveedores distintos: {detalle}. "
                             "Elige la fuente con --proveedor o deja una sola fila.")
        distintos = len({c.numero(f["volumen"]) if c.numero(f["volumen"]) is not None else c.normalizar(f["volumen"])
                         for _, f in con_volumen}) > 1
        if distintos:
            rep["conflicto"] = f"volúmenes distintos: {detalle}; decide una persona"
        limpias.append((min(n for n, _ in grupo), rep))
        for _, otra in orden[1:]:
            nota = "su volumen es distinto y no se suma" if distintos and otra["volumen"] else "su volumen no se suma"
            descartadas.append({**otra, "motivo": f"duplicado de: {rep['keyword']} ({nota})"})

    orden_campos = ["keyword", "keyword_original", "volumen", "proveedor", "volumen_otra_fuente", "conflicto"]
    orden_campos += [x for x in extra if x not in orden_campos]
    return orden_campos, [f for _, f in sorted(limpias, key=lambda x: x[0])], descartadas


def main(argv=None) -> int:
    c.preparar_consola()
    ap = argparse.ArgumentParser(description="Normaliza, deduplica y filtra keywords guardando lo descartado.")
    ap.add_argument("entrada")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--descartadas", required=True)
    ap.add_argument("--negativas")
    ap.add_argument("--marcas")
    ap.add_argument("--descartes", help="CSV keyword,motivo")
    ap.add_argument("--proveedor", help="única fuente de volumen del estudio; las demás se anotan aparte")
    a = ap.parse_args(argv)
    try:
        campos, filas = c.leer_csv(a.entrada)
        descartes = {}
        if a.descartes:
            cd, fd = c.leer_csv(a.descartes)
            if "keyword" not in cd or "motivo" not in cd:
                raise c.ErrorKwr(f"{a.descartes}: necesita las columnas keyword y motivo")
            for f in fd:
                if not f.get("motivo"):
                    raise c.ErrorKwr(f"{a.descartes}: «{f.get('keyword')}» no tiene motivo")
                descartes[c.clave(f.get("keyword", ""))] = f["motivo"]
        orden, limpias, descartadas = limpiar(
            campos, filas,
            c.leer_lista(a.negativas) if a.negativas else [],
            c.leer_lista(a.marcas) if a.marcas else [],
            descartes, a.proveedor)
        c.escribir_csv(a.salida, orden, limpias)
        c.escribir_csv(a.descartadas, orden + ["motivo"], descartadas)
    except c.ErrorKwr as exc:
        c.aviso(f"ERROR: {exc}")
        return 2
    en_conflicto = [f["keyword"] for f in limpias if f["conflicto"]]
    if en_conflicto:
        c.aviso(f"AVISO_CONFLICTO: {len(en_conflicto)} keyword(s) repetidas con cifras distintas "
                f"({', '.join(en_conflicto)}). Decide en la columna conflicto y vacíala.")
    con_volumen = [f for f in limpias if f["volumen"]]
    proveedores = sorted({c.clave(f["proveedor"]) for f in con_volumen} - {""})
    if len(proveedores) > 1:
        c.aviso(f"AVISO_PROVEEDORES: hay {len(proveedores)} fuentes de volumen ({', '.join(proveedores)}). "
                "No las ordenes ni sumes juntas: elige una con --proveedor.")
    sin_prov = sum(1 for f in con_volumen if not f["proveedor"])
    if sin_prov:
        c.aviso(f"AVISO_SIN_PROVEEDOR: {sin_prov} fila(s) traen volumen sin decir de dónde salió.")
    c.aviso(f"{len(filas)} filas: {len(limpias)} quedan, {len(descartadas)} descartadas (con motivo).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
