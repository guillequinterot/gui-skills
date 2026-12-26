#!/usr/bin/env python3
"""Huella de una pieza completa y cotejo contra `registro-puerta.csv`.

  python puerta_huella.py texto.txt video.mp4 subtitulos.srt
  python puerta_huella.py --registro registro-puerta.csv --pieza ID [--pasada texto|final] [--programar] ARCHIVOS...

Se pasan TODOS los componentes de la pieza, en el orden en que se publican: texto o caption, cada medio, miniatura,
subtítulos y el archivo de metadatos. Si cambia, falta, sobra o se reordena uno, la huella cambia.
Con un solo archivo la huella es su SHA-256 recortado a 12 caracteres.

Salida: 0 = OK (o huella impresa), 1 = NO_PASA, 2 = error de uso o de lectura.
Solo biblioteca estándar. No comprueba la calidad de la pieza: solo que lo registrado es lo que se va a usar.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

COLUMNAS = {"pieza", "huella", "pasada", "reviso_persona", "decision"}


def huella(archivos: list[Path]) -> str:
    digests = [hashlib.sha256(a.read_bytes()).digest() for a in archivos]
    total = digests[0] if len(digests) == 1 else hashlib.sha256(b"".join(digests)).digest()
    return total.hex()[:12]


def cotejar(filas: list[dict], pieza: str, pasada: str, valor: str, programar: bool) -> str | None:
    """Devuelve el motivo por el que no pasa, o None."""
    def campo(fila: dict, nombre: str) -> str:
        return (fila.get(nombre) or "").strip()

    de_la_pieza = [f for f in filas if campo(f, "pieza") == pieza]
    de_la_pasada = [f for f in de_la_pieza if campo(f, "pasada").lower() == pasada]
    if not de_la_pasada:
        return f"sin fila de la pasada '{pasada}' para la pieza '{pieza}'"
    if campo(de_la_pieza[-1], "decision").lower() != "publicar":
        return f"la última fila de la pieza dice '{campo(de_la_pieza[-1], 'decision') or 'sin decisión'}'"
    fila = de_la_pasada[-1]
    if campo(fila, "decision").lower() != "publicar":
        return f"la pasada '{pasada}' no tiene decisión 'publicar'"
    if campo(fila, "huella").lower() != valor:
        return f"la huella no coincide (registrada {campo(fila, 'huella') or 'vacía'}, actual {valor}): repite la pasada"
    if programar and pasada != "final":
        return "para programar o publicar hace falta la pasada 'final'"
    if programar and not campo(fila, "reviso_persona"):
        return "falta 'reviso_persona': nadie ha leído la pieza"
    return None


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    parser = argparse.ArgumentParser(description="Huella de una pieza completa y cotejo con el registro de la puerta.")
    parser.add_argument("archivos", nargs="+", type=Path, help="todos los componentes, en orden de publicación")
    parser.add_argument("--registro", type=Path, help="registro-puerta.csv; sin él solo imprime la huella")
    parser.add_argument("--pieza", help="valor de la columna 'pieza'")
    parser.add_argument("--pasada", choices=("texto", "final"), default="final")
    parser.add_argument("--programar", action="store_true", help="exige pasada final y reviso_persona")
    args = parser.parse_args(argv)
    if bool(args.registro) != bool(args.pieza):
        parser.error("--registro y --pieza van juntos")
    if args.programar and not args.registro:
        parser.error("--programar exige --registro y --pieza")

    try:
        valor = huella(args.archivos)
        if not args.registro:
            print(valor)
            return 0
        with args.registro.open(encoding="utf-8-sig", newline="") as fh:
            lector = csv.DictReader(fh)
            faltan = COLUMNAS - set(lector.fieldnames or [])
            if faltan:
                print(f"ERROR: al registro le faltan columnas: {', '.join(sorted(faltan))}", file=sys.stderr)
                return 2
            filas = list(lector)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    motivo = cotejar(filas, args.pieza, args.pasada, valor, args.programar)
    if motivo:
        print(f"NO_PASA: {motivo}")
        return 1
    print(f"OK {valor}: {len(args.archivos)} componente(s) coinciden con la pasada '{args.pasada}'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
