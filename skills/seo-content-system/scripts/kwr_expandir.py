#!/usr/bin/env python3
"""Arma la lista de consultas A COMPROBAR a partir de semillas: modificadores antes y después y semilla + a, b, c…
No consulta ningún buscador ni autocompletado: la salida son hipótesis, no demanda.

  python kwr_expandir.py "pintura de fachadas" "impermeabilizacion" --salida consultas.csv
  python kwr_expandir.py --archivo-semillas semillas.txt --idioma en --sin-alfabeto
  python kwr_expandir.py "cortinas" --modificadores modificadores.txt    # líneas «antes:...» o «despues:...»
"""
from __future__ import annotations

import argparse
import datetime
import string
import sys

sys.dont_write_bytecode = True
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kwr_comun as c  # noqa: E402

MODIFICADORES = {
    "es": {"antes": ["qué es", "cómo", "cuánto cuesta", "precio de", "mejor"],
           "despues": ["para", "precio", "cerca de mí", "vs"],
           "alfabeto": string.ascii_lowercase.replace("n", "nñ", 1)},
    "en": {"antes": ["what is", "how to", "how much does", "price of", "best"],
           "despues": ["for", "price", "near me", "vs"],
           "alfabeto": string.ascii_lowercase},
}
CAMPOS = ["consulta", "semilla", "modificador", "tipo", "fuente", "fecha"]
FUENTE = "expansion-propia (hipotesis, sin volumen)"


def leer_modificadores(ruta: str) -> dict[str, list[str]]:
    mods: dict[str, list[str]] = {"antes": [], "despues": []}
    for linea in c.leer_lista(ruta):
        lado, sep, texto = linea.partition(":")
        lado = c.clave(lado)
        if not sep or lado not in mods or not texto.strip():
            raise c.ErrorKwr(f"{ruta}: línea no válida {linea!r} (usa «antes:texto» o «despues:texto»)")
        mods[lado].append(c.normalizar(texto))
    return mods


def expandir(semillas: list[str], idioma: str = "es", mods: dict | None = None, alfabeto: bool = True,
             fecha: str = "") -> list[dict]:
    base = MODIFICADORES[idioma]
    mods = mods or base
    vistas: set[str] = set()
    salida: list[dict] = []

    def agregar(consulta, semilla, modificador, tipo):
        k = c.clave(consulta)
        if k and k not in vistas:
            vistas.add(k)
            salida.append({"consulta": consulta, "semilla": semilla, "modificador": modificador,
                           "tipo": tipo, "fuente": FUENTE, "fecha": fecha})

    limpias = [c.normalizar(s) for s in semillas if c.clave(s)]
    for s in limpias:  # las semillas primero: así ninguna queda tapada por una variante de otra
        agregar(s, s, "", "semilla")
    for s in limpias:
        for m in mods.get("antes", []):
            agregar(f"{m} {s}", s, m, "antes")
        for m in mods.get("despues", []):
            agregar(f"{s} {m}", s, m, "despues")
        if alfabeto:
            for letra in base["alfabeto"]:
                agregar(f"{s} {letra}", s, letra, "alfabeto")
    return salida


def main(argv=None) -> int:
    c.preparar_consola()
    ap = argparse.ArgumentParser(description="Expande semillas en consultas a comprobar (sin consultar buscadores).")
    ap.add_argument("semillas", nargs="*")
    ap.add_argument("--archivo-semillas")
    ap.add_argument("--idioma", choices=sorted(MODIFICADORES), default="es")
    ap.add_argument("--modificadores", help="archivo que reemplaza los modificadores del idioma")
    ap.add_argument("--sin-alfabeto", action="store_true")
    ap.add_argument("--fecha", default=datetime.date.today().isoformat())
    ap.add_argument("--salida", default="-")
    a = ap.parse_args(argv)
    try:
        semillas = list(a.semillas) + (c.leer_lista(a.archivo_semillas) if a.archivo_semillas else [])
        if not semillas:
            raise c.ErrorKwr("faltan semillas (como argumentos o con --archivo-semillas)")
        mods = leer_modificadores(a.modificadores) if a.modificadores else None
        filas = expandir(semillas, a.idioma, mods, not a.sin_alfabeto, a.fecha)
        c.escribir_csv(a.salida, CAMPOS, filas)
    except c.ErrorKwr as exc:
        c.aviso(f"ERROR: {exc}")
        return 2
    c.aviso(f"{len(filas)} consultas a comprobar de {len(semillas)} semilla(s). Son hipótesis: sin volumen hasta validarlas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
