#!/usr/bin/env python3
"""Limpia una lista cruda de keywords sin borrar nada en silencio: cada descarte queda en otro CSV con su motivo.
Nunca suma volúmenes (las fuentes pueden agrupar ya las variantes) y avisa si hay más de un proveedor de volumen.
Si una keyword repetida trae volumen de proveedores distintos, se detiene. Si el proveedor es el mismo y la cifra no,
conserva una, la marca en la columna conflicto y la decide una persona.

Con métricas de Search Console (clics, impresiones, ctr, posicion) no se pierde ninguna: las variantes solo se suman si
salen de la misma propiedad, periodo, país y dimensiones (columnas propiedad y periodo o desde/hasta, o la declaración
--misma-exportacion); se recalculan CTR y posición ponderada por impresiones. Si no se puede saber o las filas se
solapan, todas quedan en la salida, con el motivo en gsc_nota.

  python kwr_limpiar.py crudo.csv --salida limpio.csv --descartadas descartadas.csv \\
      --negativas negativas.txt --marcas marcas.txt --descartes juicio.csv --proveedor keyword-planner
  python kwr_limpiar.py gsc.csv --salida limpio.csv --descartadas descartadas.csv --misma-exportacion

Entrada: columna keyword (o consulta, query); opcionales volumen/search_volume y proveedor/volume_provider.
--descartes: CSV keyword,motivo con el juicio de relevancia hecho por una persona o por la IA (homónimos, fuera de tema).
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kwr_comun as c  # noqa: E402

ALIAS_KW = ("keyword", "consulta", "query", "keyword_original")
ALIAS_VOL = ("volumen", "search_volume", "volume")
ALIAS_PROV = ("proveedor", "volume_provider")
ALIAS_GSC = {"clics": ("clics", "clicks"), "impresiones": ("impresiones", "impressions"), "ctr": ("ctr",),
             "posicion": ("posicion", "position")}


def contiene(texto_clave: str, terminos: list[str]) -> str | None:
    """Coincidencia por palabra o frase completa, sin tildes."""
    marco = f" {texto_clave} "
    return next((t for t in terminos if c.clave(t) and f" {c.clave(t)} " in marco), None)


def entero(valor) -> int | None:
    s = str(valor or "").strip().replace(" ", "").replace("\u00a0", "")
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        return int(re.sub(r"[.,]", "", s))
    return int(float(s)) if re.fullmatch(r"\d+(\.0+)?", s) else None


def decimal(valor) -> float | None:
    """CTR y posición nunca llevan separador de miles: «0.033» es un decimal, no 33."""
    s = str(valor or "").strip().rstrip("%").strip().replace(",", ".")
    return float(s) if re.fullmatch(r"\d+(\.\d+)?", s) else None


def columnas_gsc(campos) -> dict[str, str]:
    """{métrica: columna} solo si hay clics o impresiones."""
    por_clave = {c.clave(x): x for x in campos}
    cols = {m: por_clave[a] for m, alias in ALIAS_GSC.items() for a in alias if a in por_clave}
    return cols if "clics" in cols or "impresiones" in cols else {}


def origen_conocido(filas: list[dict]) -> bool:
    """Las propias columnas dicen la propiedad y el periodo de cada fila."""
    def tiene(*nombres):
        return all(f.get(n) for f in filas for n in nombres)
    return (tiene("propiedad") or tiene("property")) and (
        tiene("periodo") or tiene("desde", "hasta") or tiene("startdate", "enddate"))


def sumar_gsc(filas: list[dict], cols: dict[str, str]) -> dict[str, str] | None:
    """Métricas de filas disjuntas. None si algún dato necesario falta o no se entiende: no se suma a medias."""
    imp = [entero(f.get(cols["impresiones"])) for f in filas] if "impresiones" in cols else []
    clics = [entero(f.get(cols["clics"])) for f in filas] if "clics" in cols else []
    if None in imp or None in clics or (("ctr" in cols or "posicion" in cols) and not sum(imp)):
        return None
    res = {}
    if clics:
        res[cols["clics"]] = str(sum(clics))
    if imp:
        res[cols["impresiones"]] = str(sum(imp))
    if "ctr" in cols:
        if not clics:
            return None
        ctr = sum(clics) / sum(imp)
        porcentaje = any("%" in str(f.get(cols["ctr"], "")) for f in filas)
        res[cols["ctr"]] = f"{ctr * 100:.2f}%" if porcentaje else f"{ctr:.4f}"
    if "posicion" in cols:
        pos = [decimal(f.get(cols["posicion"])) for f in filas]
        if None in pos:
            return None
        res[cols["posicion"]] = f"{sum(p * i for p, i in zip(pos, imp)) / sum(imp):.2f}"
    return res


def unir_gsc(orden: list, cols: dict, dims: list, lineas: dict, misma_exportacion: bool):
    """Reparte las filas repetidas de una keyword en (las que quedan, las que se funden en otra).
    orden: [(n, fila)] con la representante primero. Devuelve ([(n, fila)], [(n, fila, motivo)])."""
    con = [x for x in orden if any(x[1].get(col) for col in cols.values())]
    sin = [x for x in orden if x not in con]
    grupos: dict[tuple, list] = {}
    for x in con:
        grupos.setdefault(tuple(x[1].get(d, "") for d in dims), []).append(x)
    quedan, fundidas = [], []
    for grupo in grupos.values():
        if len(grupo) == 1:
            quedan.append(grupo[0])
            continue
        filas = [f for _, f in grupo]
        sumas, motivo = None, ""
        if len({c.normalizar(f["keyword_original"]) for f in filas}) < len(filas):
            motivo = "filas solapadas (la misma consulta con las mismas dimensiones)"
        elif not (misma_exportacion or origen_conocido(filas)):
            motivo = "no consta que sean de la misma propiedad y periodo (--misma-exportacion si lo son)"
        elif (sumas := sumar_gsc(filas, cols)) is None:
            motivo = "faltan métricas o no se entienden"
        if motivo:
            for n, f in grupo:
                f["gsc_nota"] = f"sin sumar: {motivo}; decide una persona"
            quedan.extend(grupo)
            continue
        n_rep, rep = grupo[0]
        total = {**rep, **sumas, "gsc_nota": "suma de " + str(len(grupo)) + " filas (líneas "
                 + ", ".join(str(lineas[n]) for n, _ in sorted(grupo, key=lambda x: x[0])) + ")"}
        quedan.append((n_rep, total))
        fundidas.extend((n, f, f"duplicado de: {rep['keyword']} (clics e impresiones sumados en esa fila)")
                        for n, f in grupo[1:])
    if len(grupos) > 1:  # la misma consulta en otra página, país, fecha…: cada una conserva sus cifras
        for _, f in quedan:
            f["gsc_nota"] = f.get("gsc_nota") or "repetida con otras dimensiones: no se une"
    if not quedan:
        quedan, sin = sin[:1], sin[1:]
    for n, f in sin:  # filas sin métricas: duplicados corrientes; su volumen no se pierde
        rep = quedan[0][1]
        if f["volumen"] and not rep["volumen"]:
            rep["volumen"], rep["proveedor"] = f["volumen"], f["proveedor"]
        fundidas.append((n, f, f"duplicado de: {rep['keyword']} (su volumen no se suma)"))
    return quedan, fundidas


def limpiar(campos, filas, negativas=(), marcas=(), descartes=None, proveedor=None, misma_exportacion=False):
    col_kw = c.columna(campos, *ALIAS_KW)
    if not col_kw:
        raise c.ErrorKwr("falta la columna keyword (o consulta, query)")
    col_vol, col_prov = c.columna(campos, *ALIAS_VOL), c.columna(campos, *ALIAS_PROV)
    descartes = descartes or {}
    if proveedor and col_vol and not col_prov:
        raise c.ErrorKwr("--proveedor necesita una columna proveedor (o volume_provider) que diga de dónde sale cada volumen")
    propias = (col_kw, col_vol, col_prov, "keyword_original", "volumen_otra_fuente", "conflicto", "gsc_nota")
    extra = [x for x in campos if x not in propias]
    gsc = columnas_gsc(extra)
    dims = [x for x in extra if x not in gsc.values() and x != "sospechosa"]
    descartadas, vivas, lineas = [], {}, {}

    for n, fila in enumerate(filas):
        original = fila.get(col_kw, "")
        fila_out = {x: fila.get(x, "") for x in extra}
        fila_out.update(keyword=c.normalizar(original), keyword_original=original,
                        volumen=fila.get(col_vol, "") if col_vol else "",
                        proveedor=fila.get(col_prov, "") if col_prov else "",
                        volumen_otra_fuente=fila.get("volumen_otra_fuente", ""),
                        conflicto=fila.get("conflicto", ""), gsc_nota="")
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
        if gsc and len(grupo) > 1:
            quedan, fundidas = unir_gsc(orden, gsc, dims, lineas, misma_exportacion)
            marcada = next((f["sospechosa"] for _, f in grupo if f.get("sospechosa")), "")
            for n, f in quedan:
                if marcada:
                    f["sospechosa"] = f.get("sospechosa") or marcada
                if distintos:
                    f["conflicto"] = rep["conflicto"]
                limpias.append((n, f))
            descartadas.extend({**f, "motivo": motivo} for _, f, motivo in fundidas)
            continue
        limpias.append((min(n for n, _ in grupo), rep))
        for _, otra in orden[1:]:
            nota = "su volumen es distinto y no se suma" if distintos and otra["volumen"] else "su volumen no se suma"
            descartadas.append({**otra, "motivo": f"duplicado de: {rep['keyword']} ({nota})"})

    orden_campos = ["keyword", "keyword_original", "volumen", "proveedor", "volumen_otra_fuente", "conflicto"]
    orden_campos += [x for x in extra if x not in orden_campos]
    if gsc:
        orden_campos.append("gsc_nota")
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
    ap.add_argument("--misma-exportacion", action="store_true",
                    help="declaras que las filas de Search Console son de una sola propiedad, periodo, país y dimensiones")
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
            descartes, a.proveedor, a.misma_exportacion)
        c.escribir_csv(a.salida, orden, limpias)
        c.escribir_csv(a.descartadas, orden + ["motivo"], descartadas)
    except c.ErrorKwr as exc:
        c.aviso(f"ERROR: {exc}")
        return 2
    en_conflicto = [f["keyword"] for f in limpias if f["conflicto"]]
    if en_conflicto:
        c.aviso(f"AVISO_CONFLICTO: {len(en_conflicto)} keyword(s) repetidas con cifras distintas "
                f"({', '.join(en_conflicto)}). Decide en la columna conflicto y vacíala.")
    sin_sumar = [f for f in limpias if f.get("gsc_nota", "").startswith(("sin sumar", "repetida"))]
    if sin_sumar:
        motivos = sorted({f["gsc_nota"] for f in sin_sumar})
        c.aviso(f"AVISO_GSC_SIN_SUMAR: {len(sin_sumar)} fila(s) repetidas quedan separadas para no perder métricas: "
                + " | ".join(motivos))
    sumadas = sum(1 for f in limpias if f.get("gsc_nota", "").startswith("suma de"))
    if sumadas:
        c.aviso(f"AVISO_GSC_SUMADO: {sumadas} keyword(s) con clics e impresiones sumados y CTR y posición recalculados.")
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
