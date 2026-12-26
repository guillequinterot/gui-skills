#!/usr/bin/env python3
"""Arma la lista de consultas A COMPROBAR a partir de semillas: modificadores antes y después y semilla + a, b, c…
No consulta ningún buscador ni autocompletado: la salida son hipótesis, no demanda.
Por defecto solo salen frases completas (uso=consulta). Con --prefijos se añaden las abiertas («landing page para»,
semilla + letra) marcadas uso=prefijo: sirven para teclearlas a mano en el buscador, no son consultas.

  python kwr_expandir.py "pintura de fachadas" "impermeabilizacion" --salida consultas.csv
  python kwr_expandir.py --archivo-semillas semillas.txt --idioma en --sin-alfabeto
  python kwr_expandir.py "cortinas" --modificadores modificadores.txt    # «antes:», «despues:» o «plantilla:»
      (una plantilla por idioma y tipo de semilla, revisada por una persona: «plantilla:cómo elegir {semilla}»)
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
    "es": {"antes": ["qué es", "cuánto cuesta", "precio de", "mejor"],
           "despues": ["precio", "cerca de mí"],
           "plantilla": [],
           "prefijo_antes": ["cómo"],
           "prefijo_despues": ["para", "vs"],
           "alfabeto": string.ascii_lowercase.replace("n", "nñ", 1)},
    "en": {"antes": ["what is", "price of", "best"],
           "despues": ["price", "near me"],
           "plantilla": ["how much does {semilla} cost"],
           "prefijo_antes": ["how to"],
           "prefijo_despues": ["for", "vs"],
           "alfabeto": string.ascii_lowercase},
}
CAMPOS = ["consulta", "semilla", "modificador", "tipo", "uso", "fuente", "fecha"]
ABIERTAS = {"a", "con", "de", "del", "el", "en", "la", "o", "para", "por", "sin", "vs", "y",
            "and", "for", "in", "of", "or", "to", "with"}  # una frase que termina así está cortada
FUENTE = "expansion-propia (hipotesis, sin volumen)"


def leer_modificadores(ruta: str) -> dict[str, list[str]]:
    mods: dict[str, list[str]] = {"antes": [], "despues": [], "plantilla": []}
    for linea in c.leer_lista(ruta):
        lado, sep, texto = linea.partition(":")
        lado = c.clave(lado)
        if not sep or lado not in mods or not texto.strip():
            raise c.ErrorKwr(f"{ruta}: línea no válida {linea!r} (usa «antes:», «despues:» o «plantilla:» con texto)")
        if lado == "plantilla" and "{semilla}" not in texto:
            raise c.ErrorKwr(f"{ruta}: la plantilla {linea!r} necesita {{semilla}}")
        mods[lado].append(c.normalizar(texto))
    return mods


def expandir(semillas: list[str], idioma: str = "es", mods: dict | None = None, alfabeto: bool = True,
             fecha: str = "", prefijos: bool = False) -> list[dict]:
    base = MODIFICADORES[idioma]
    mods = mods or base
    vistas: set[str] = set()
    salida: list[dict] = []

    def agregar(consulta, semilla, modificador, tipo, uso=""):
        k = c.clave(consulta)
        if k and k not in vistas:
            vistas.add(k)
            if not uso:
                uso = "prefijo" if tipo != "semilla" and k.split()[-1] in ABIERTAS else "consulta"
            salida.append({"consulta": consulta, "semilla": semilla, "modificador": modificador,
                           "tipo": tipo, "uso": uso, "fuente": FUENTE, "fecha": fecha})

    limpias = [c.normalizar(s) for s in semillas if c.clave(s)]
    for s in limpias:  # las semillas primero: así ninguna queda tapada por una variante de otra
        agregar(s, s, "", "semilla")
    for s in limpias:
        for m in mods.get("antes", []):
            agregar(f"{m} {s}", s, m, "antes")
        for m in mods.get("despues", []):
            agregar(f"{s} {m}", s, m, "despues")
        for m in mods.get("plantilla", []):
            agregar(m.replace("{semilla}", s), s, m, "plantilla")
        if not prefijos:
            continue
        for m in base["prefijo_antes"]:
            agregar(f"{m} {s}", s, m, "antes", "prefijo")
        for m in base["prefijo_despues"]:
            agregar(f"{s} {m}", s, m, "despues", "prefijo")
        if alfabeto:
            for letra in base["alfabeto"]:
                agregar(f"{s} {letra}", s, letra, "alfabeto", "prefijo")
    return salida


def main(argv=None) -> int:
    c.preparar_consola()
    ap = argparse.ArgumentParser(description="Expande semillas en consultas a comprobar (sin consultar buscadores).")
    ap.add_argument("semillas", nargs="*")
    ap.add_argument("--archivo-semillas")
    ap.add_argument("--idioma", choices=sorted(MODIFICADORES), default="es")
    ap.add_argument("--modificadores", help="archivo que reemplaza los modificadores del idioma")
    ap.add_argument("--prefijos", action="store_true", help="añade frases abiertas para teclear en el autocompletado")
    ap.add_argument("--sin-alfabeto", action="store_true", help="con --prefijos, omite semilla + letra")
    ap.add_argument("--fecha", default=datetime.date.today().isoformat())
    ap.add_argument("--salida", default="-")
    a = ap.parse_args(argv)
    try:
        semillas = list(a.semillas) + (c.leer_lista(a.archivo_semillas) if a.archivo_semillas else [])
        if not semillas:
            raise c.ErrorKwr("faltan semillas (como argumentos o con --archivo-semillas)")
        mods = leer_modificadores(a.modificadores) if a.modificadores else None
        filas = expandir(semillas, a.idioma, mods, not a.sin_alfabeto, a.fecha, a.prefijos)
        c.escribir_csv(a.salida, CAMPOS, filas)
    except c.ErrorKwr as exc:
        c.aviso(f"ERROR: {exc}")
        return 2
    abiertas = sum(1 for f in filas if f["uso"] == "prefijo")
    c.aviso(f"{len(filas) - abiertas} consultas a comprobar de {len(semillas)} semilla(s)"
            + (f" y {abiertas} prefijos para autocompletado" if abiertas else "")
            + ". Son hipótesis: sin volumen hasta validarlas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
