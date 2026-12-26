#!/usr/bin/env python
"""Musica para video (sub-skill video-musica): opcion 1 ACE-Step en local, revision de silencios y nivel, y memoria de piezas.
La opcion 2 (musica compuesta por Claude con codigo) es musica_claude.py.

Uso:
  python musica.py ace --prompt "instrumental calida, piano y percusion ligera, sin voz" --duracion 20 -o ace.wav [--seed 42] [--dry-run]
  python musica.py revisar pieza.wav [--duracion 20]                      # solo mide
  python musica.py revisar pieza.wav --duracion 20 --corregir -o pieza_ok.wav
  python musica.py recordar --motor ace|claude --pieza "..." --estado aprobada|rechazada|decision --cita "palabras textuales" [--receta "..."]
  python musica.py memoria [--motor ace|claude]

Rutas de este PC (~/.gui-skills/config.json, nunca en el repo): audio_cpp_musica_cli, ace_step_model.
Medido (Ryzen 7 3700U, Vega 10, 2026-12-26): 20 s en ~12 min por tramos con Vulkan; de una vez, Vulkan falla (ErrorDeviceLost).
La pieza medida quedo muda los ultimos ~4 s y con pico +0.2 dB: por eso se pide con margen y SIEMPRE se revisa.
No puede oir: aprobar o rechazar es de una persona que escucha.
"""
import argparse, datetime, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _common import FFMPEG, config_valor, memory_dir  # noqa: E402

LUFS, TP = -16.0, -1.5
UMBRAL_SILENCIO, MIN_SILENCIO = -50, 0.5


def interpretar(err):
    """Salida de ffmpeg (silencedetect + ebur128=peak=true) -> duracion, LUFS, pico real y silencios [(ini, fin)]."""
    d = re.search(r"Duration: (\d+):(\d+):(\d+\.?\d*)", err)
    dur = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else 0.0
    ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    fin = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", err)]
    silencios = [(max(0.0, a), fin[i] if i < len(fin) else dur) for i, a in enumerate(ini)]
    resumen = err[err.rfind("Summary:"):] if "Summary:" in err else ""
    lufs = re.search(r"[I]:\s+(-?[\d.]+) LUFS", resumen)
    pico = re.search(r"Peak:\s+(-?[\d.]+) dBFS", resumen)
    return {"duracion": dur, "lufs": float(lufs.group(1)) if lufs else None, "pico": float(pico.group(1)) if pico else None,
            "silencios": silencios}


def diagnostico(m, pedida=None):
    """Tramo util y lista de problemas."""
    dur, sil = m["duracion"], m["silencios"]
    ini = next((b for a, b in sil if a <= 0.05), 0.0)
    fin = next((a for a, b in reversed(sil) if b >= dur - 0.1), dur)
    problemas = []
    if ini > 0.3:
        problemas.append(f"arranca mudo {ini:.1f} s")
    if dur - fin > 0.7:
        problemas.append(f"cola muda de {dur - fin:.1f} s (desde {fin:.1f} s)")
    huecos = [(a, b) for a, b in sil if a > ini + 0.05 and b < fin - 0.05]
    if huecos:
        problemas.append("huecos mudos dentro: " + ", ".join(f"{a:.1f}-{b:.1f} s" for a, b in huecos))
    if m["pico"] is None or m["lufs"] is None:
        problemas.append("no se pudo medir el nivel")
    else:
        if m["pico"] > -1.0:
            problemas.append(f"pico {m['pico']:+.1f} dB (maximo -1.0)")
        if abs(m["lufs"] - LUFS) > 1.5:
            problemas.append(f"{m['lufs']:.1f} LUFS (objetivo {LUFS:.0f})")
    util = max(0.0, fin - ini)
    if pedida and util < pedida - 0.1:
        problemas.append(f"solo {util:.1f} s utiles de {pedida:.1f} pedidos: regenerar (otra semilla o mas margen)")
    return ini, fin, problemas


def medir(ruta):
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", ruta, "-vn", "-af",
                        f"silencedetect=noise={UMBRAL_SILENCIO}dB:d={MIN_SILENCIO},ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ERROR ffmpeg: " + r.stderr[-300:])
    return interpretar(r.stderr)


def nueva(ruta):
    if os.path.exists(ruta):
        sys.exit(f"ya existe {ruta}: usa otro nombre (no se sobrescribe)")
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)


def filtro_correccion(ini, largo, fundido, medida=None):
    """Recorte + fundidos + loudnorm (dos pasadas si hay `medida`) + remuestreo a 48 kHz."""
    f = [f"atrim=start={ini:.3f}:duration={largo:.3f}", "asetpts=PTS-STARTPTS", "afade=t=in:d=0.05",
         f"afade=t=out:st={max(0.0, largo - fundido):.3f}:d={fundido:.3f}"]
    ln = f"loudnorm=I={LUFS}:TP={TP}:LRA=11"
    if medida:
        ln += (f":measured_I={medida['input_i']}:measured_TP={medida['input_tp']}:measured_LRA={medida['input_lra']}"
               f":measured_thresh={medida['input_thresh']}:offset={medida['target_offset']}:linear=true")
    return ",".join(f + [ln])


def corregir(entrada, salida, pedida=None, fundido=1.5):
    nueva(salida)
    m = medir(entrada)
    ini, fin, _ = diagnostico(m, pedida)
    largo = min(pedida, fin - ini) if pedida else fin - ini
    if largo <= 0:
        sys.exit("ERROR: la pieza esta muda entera")
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", entrada, "-af",
                        filtro_correccion(ini, largo, fundido) + ":print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        medida = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    except ValueError:
        medida = None
    r = subprocess.run([FFMPEG, "-v", "error", "-n", "-i", entrada, "-af", filtro_correccion(ini, largo, fundido, medida),
                        "-ar", "48000", "-c:a", "pcm_s24le", salida], capture_output=True, text=True)
    if r.returncode:
        sys.exit("ERROR ffmpeg: " + r.stderr[-300:])


def informar(ruta, pedida=None):
    m = medir(ruta)
    ini, fin, problemas = diagnostico(m, pedida)
    print(f"{os.path.basename(ruta)}: {m['duracion']:.2f} s, util {ini:.2f}-{fin:.2f} s, {m['lufs']} LUFS, pico {m['pico']} dB")
    print("  " + ("\n  ".join(problemas) if problemas else "sin problemas medibles (que suene bien lo decide quien escucha)"))
    return 1 if problemas else 0


def cmd_ace(a, salida):
    cli = config_valor("audio_cpp_musica_cli", "VEA_AUDIO_CPP_MUSICA_CLI") or "<audio_cpp_musica_cli>"
    modelo = config_valor("ace_step_model", "VEA_ACE_STEP_MODEL") or "<ace_step_model>"
    cmd = [cli, "--task", "gen", "--family", "ace_step", "--model", modelo, "--backend", a.backend, "--task-route", "text2music",
           "--text", a.prompt, "--lyrics", "[Instrumental]", "--duration-seconds", f"{a.duracion + a.margen:g}",
           "--seed", str(a.seed), "--metrics", "--out", salida]
    if a.backend == "vulkan":                  # por tramos: de una vez se cae el dispositivo
        cmd += ["--session-option", "ace_step.vae_tile_frames=128", "--session-option", "ace_step.vae_tile_overlap_frames=32"]
    return cmd


def ace(a):
    crudo = os.path.splitext(a.out)[0] + ".raw.wav"
    cmd = cmd_ace(a, crudo)
    if a.dry_run:
        print(subprocess.list2cmdline(cmd))
        print(f"despues: recortar silencios, cortar a {a.duracion:g} s, {LUFS} LUFS / {TP} dBTP -> {a.out}")
        return 0
    for p in (cmd[0], cmd[cmd.index("--model") + 1]):
        if not os.path.exists(p):
            sys.exit(f"ERROR: ACE-Step no disponible en este PC ({p}). Usa musica_claude.py y dilo.")
    nueva(a.out)
    nueva(crudo)
    print(f"generando {a.duracion + a.margen:g} s (medido: ~12 min por cada 20 s)", flush=True)
    t = time.monotonic()
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not os.path.exists(crudo):
        sys.exit("ERROR audio.cpp: " + (r.stderr or r.stdout)[-600:])
    with open(os.path.splitext(a.out)[0] + ".json", "w", encoding="utf-8") as f:
        json.dump({"motor": "ace", "prompt": a.prompt, "seed": a.seed, "pedidos_s": a.duracion, "margen_s": a.margen,
                   "backend": a.backend, "segundos_de_computo": round(time.monotonic() - t, 1)}, f, ensure_ascii=False, indent=1)
    corregir(crudo, a.out, a.duracion)
    return informar(a.out, a.duracion)


def ruta_memoria():
    return os.path.join(memory_dir(), "musica-piezas.jsonl")


def recordar(a):
    if not (a.cita or "").strip():
        sys.exit("ERROR: --cita exige las palabras textuales del usuario (sin cita no se recuerda nada como aprobado o rechazado)")
    os.makedirs(memory_dir(), exist_ok=True)
    fila = {"fecha": a.fecha or datetime.date.today().isoformat(), "motor": a.motor, "pieza": a.pieza, "estado": a.estado,
            "cita": a.cita.strip(), "receta": a.receta or ""}
    with open(ruta_memoria(), "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    print("guardado en", ruta_memoria(), "\nOjo: el repo no admite nombres de clientes ni de marcas en la pieza, la cita o la receta.")
    return 0


def leer_memoria(motor=None):
    if not os.path.exists(ruta_memoria()):
        return []
    with open(ruta_memoria(), encoding="utf-8") as f:
        filas = [json.loads(x) for x in f if x.strip()]
    return [x for x in filas if not motor or x["motor"] in (motor, "ambos")]


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("ace")
    g.add_argument("--prompt", required=True)
    g.add_argument("--duracion", type=float, default=20.0)
    g.add_argument("--margen", type=float, default=5.0, help="segundos de mas que se piden y luego se recortan")
    g.add_argument("--seed", type=int, default=42)
    g.add_argument("--backend", default="vulkan", choices=["vulkan", "cpu"])
    g.add_argument("-o", "--out", required=True)
    g.add_argument("--dry-run", action="store_true")
    r = sub.add_parser("revisar")
    r.add_argument("archivo")
    r.add_argument("--duracion", type=float)
    r.add_argument("--corregir", action="store_true")
    r.add_argument("-o", "--out")
    r.add_argument("--fundido", type=float, default=1.5)
    n = sub.add_parser("recordar")
    n.add_argument("--motor", required=True, choices=["ace", "claude", "ambos"])
    n.add_argument("--pieza", required=True)
    n.add_argument("--estado", required=True, choices=["aprobada", "rechazada", "decision"])
    n.add_argument("--cita", required=True)
    n.add_argument("--receta")
    n.add_argument("--fecha")
    m = sub.add_parser("memoria")
    m.add_argument("--motor", choices=["ace", "claude"])
    return ap


def main():
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(errors="replace")
        except Exception:
            pass
    a = build_parser().parse_args()
    if a.cmd == "ace":
        return ace(a)
    if a.cmd == "revisar":
        if not a.corregir:
            return informar(a.archivo, a.duracion)
        if not a.out:
            sys.exit("--corregir necesita -o salida.wav")
        corregir(a.archivo, a.out, a.duracion, a.fundido)
        return informar(a.out, a.duracion)
    if a.cmd == "recordar":
        return recordar(a)
    filas = leer_memoria(a.motor)
    for x in filas:
        print(f"{x['fecha']}  {x['motor']:<7}{x['estado']:<10}{x['pieza']}: «{x['cita']}»" + (f"\n    receta: {x['receta']}" if x["receta"] else ""))
    if not filas:
        print("memoria vacia")
    return 0


if __name__ == "__main__":
    sys.exit(main())
