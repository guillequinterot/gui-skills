#!/usr/bin/env python
"""Elige efectos de sonido de la biblioteca CC0 de la skill (sub-skill video-efectos). No genera ni descarga audio.

Uso:
  python efectos.py lista [--categoria pop]
  python efectos.py elegir --cues cues.json [-o efectos.json] [--credits CREDITS.txt] [--seed 1]

cues.json: el mismo de sync_audit.py, [{"t": 2.0, "type": "scene_cut", "id": "..."}] (o "f" + "fps").
`type` puede ser un tipo de evento (mapa del manifest: movement, scene_cut, appear, click, typing, build_up, reveal, success,
error_or_tech, hover_or_small_ui, bed) o una categoria (pop, riser...). Que cue merece sonido lo decide la gramatica de
references/sound-design.md: este script solo varia la toma (nunca la misma muestra dos veces seguidas en una categoria).
"""
import argparse, json, os, random, sys

BIBLIOTECA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx-cc0")


def manifest():
    with open(os.path.join(BIBLIOTECA, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


def elegir(cues, m=None, seed=1):
    """Devuelve (asignaciones, sin_sonido)."""
    m = m or manifest()
    rng = random.Random(seed)
    por_cat = {}
    for s in m["bundled"]:
        por_cat.setdefault(s["category"], []).append(s)
    usados, ultimo, elegidos, sin = {}, {}, [], []
    for c in cues:
        tipo = c.get("type", "")
        cat = m["category_map"].get(tipo, tipo)
        if cat not in por_cat:
            sin.append(c)
            continue
        pool = [s for s in por_cat[cat] if s["file"] != ultimo.get(cat)] or por_cat[cat]
        menos = min(usados.get(s["file"], 0) for s in pool)
        s = rng.choice([s for s in pool if usados.get(s["file"], 0) == menos])
        usados[s["file"]] = usados.get(s["file"], 0) + 1
        ultimo[cat] = s["file"]
        t = c["t"] if "t" in c else c["f"] / c.get("fps", 30)
        elegidos.append({"t": t, "type": tipo, "id": c.get("id"), "categoria": cat, "archivo": s["file"],
                         "duracion_s": s["duration_s"], "licencia": s["license"], "atribucion": s["attribution"], "fuente": s["source_url"]})
    return elegidos, sin


def creditos(elegidos):
    filas = sorted({f"{e['archivo']} | {e['licencia']} | {e['atribucion']} | {e['fuente']}" for e in elegidos})
    return "Efectos de sonido (CC0; credito voluntario)\n" + "\n".join(filas) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    li = sub.add_parser("lista")
    li.add_argument("--categoria")
    el = sub.add_parser("elegir")
    el.add_argument("--cues", required=True)
    el.add_argument("-o", "--out")
    el.add_argument("--credits")
    el.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    m = manifest()
    if a.cmd == "lista":
        for s in m["bundled"]:
            if not a.categoria or s["category"] == a.categoria:
                print(f"{s['category']:<11}{s['duration_s']:>6.2f} s  {s['file']}")
        print("biblioteca:", BIBLIOTECA)
        return 0
    with open(a.cues, encoding="utf-8-sig") as f:
        cues = json.load(f)
    elegidos, sin = elegir(cues, m, a.seed)
    salida = {"biblioteca": BIBLIOTECA, "efectos": elegidos, "sin_sonido": sin}
    texto = json.dumps(salida, ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(texto)
    print(texto if not a.out else f"{len(elegidos)} efectos, {len(sin)} cues sin sonido -> {a.out}")
    if a.credits:
        with open(a.credits, "w", encoding="utf-8") as f:
            f.write(creditos(elegidos))
    return 0


if __name__ == "__main__":
    sys.exit(main())
