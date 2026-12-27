#!/usr/bin/env python
"""Voz en off desde un guion, con el orden de voces aprobado (sub-skill video-voz).

Uso (Python base; Kokoro y Chatterbox corren en su propio entorno, que el script llama solo):
  python voz.py --lista
  python voz.py --doctor
  python voz.py guion.txt -o salida/ [--voz CLAVE | --genero mujer|hombre] [--seed N] [--align] [--lang es-419]
  python voz.py guion.txt -o salida/ --voz ryan --dry-run      # muestra los comandos; NO genera audio
  python voz.py guion.txt --estimar                            # tiempo aproximado por voz; NO genera audio

Guion: la sintaxis de align_script.py ([#marca], [pause 0.6], {mostrado|hablado}, lineas `> nota`, linea en blanco = parrafo).
Salida: salida/voz.wav (24 kHz mono, -16 LUFS), voz-meta.json (voz, semilla, ajustes) y con --align los tiempos por palabra y el SRT.
Codigo 4: la voz se genero, pero Whisper oyo algo distinto al guion (queda en salida/ALERTA-VOZ.txt): escuchar antes de entregar.
Semilla: audio.cpp y Chatterbox eligen una al azar si no se pasa. Aqui SIEMPRE se fija una y se guarda en voz-meta.json: para repetir
una toma aprobada se usa la misma carpeta de salida o --seed N.
Rutas de este PC (~/.gui-skills/config.json, nunca en el repo): audio_cpp_voz_cli, qwen_customvoice_dir, qwen_voicedesign_dir,
chatterbox_python, chatterbox_model_dir, chatterbox_pkuseg_dir, chatterbox_hf_home. Kokoro: ~/.gui-skills/kokoro (voz_local.py).
No puede oir: la voz la decide una persona que escucha.
"""
import argparse, hashlib, json, os, random, subprocess, sys, time, wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _common import FFMPEG, config_valor  # noqa: E402
import voz_local  # noqa: E402
import align_script  # noqa: E402

# Orden de uso aprobado por el usuario (2026-12-26): 1 Qwen, 2 Chatterbox, 3 Kokoro, 4 ElevenLabs por Magnific.
# Las descripciones (instruct), las voces fijas y el atempo son EXACTAMENTE los de las muestras que se oyeron y aprobaron.
VOCES = [
    {"clave": "narradora", "grupo": 1, "motor": "qwen-design", "genero": "mujer",
     "instruct": "Serene female narrator, calm, clear and unhurried, speaking Spanish."},
    {"clave": "ryan", "grupo": 1, "motor": "qwen-custom", "genero": "hombre", "speaker": "Ryan", "atempo": 1.3},
    {"clave": "serena", "grupo": 1, "motor": "qwen-custom", "genero": "mujer", "speaker": "Serena", "atempo": 1.15},
    {"clave": "vivian", "grupo": 1, "motor": "qwen-custom", "genero": "mujer", "speaker": "Vivian", "atempo": 1.2},
    {"clave": "colombiana", "grupo": 1, "motor": "qwen-design", "genero": "mujer",
     "instruct": "Young Colombian woman, warm and approachable voice, speaking Spanish with a Colombian accent."},
    {"clave": "colombiano", "grupo": 1, "motor": "qwen-design", "genero": "hombre",
     "instruct": "Colombian adult man, friendly and close conversational voice, speaking Spanish with a Colombian accent."},
    {"clave": "chatterbox-serena", "grupo": 2, "motor": "chatterbox", "genero": None, "exaggeration": 0.3},
    {"clave": "chatterbox-expresiva", "grupo": 2, "motor": "chatterbox", "genero": None, "exaggeration": 0.7},
    {"clave": "dora", "grupo": 3, "motor": "kokoro", "genero": "mujer", "voice": "ef_dora"},
    {"clave": "alex", "grupo": 3, "motor": "kokoro", "genero": "hombre", "voice": "em_alex"},
    {"clave": "elevenlabs", "grupo": 4, "motor": "magnific", "genero": None},
]
MIN_POR_MIN = {"kokoro": 1, "qwen-custom": 17, "qwen-design": 17, "chatterbox": 23}   # medido con el PC ocupado; orientativo
KOKORO_PY = os.path.join(voz_local.KDIR, "venv", "Scripts", "python.exe")
LOUDNORM = "loudnorm=I=-16:TP=-1.5:LRA=11"
SR = 24000
ALERTA_GUION = 4                       # la voz salio, pero Whisper oyo algo distinto al guion: no es un fallo
ARCHIVO_ALERTA = "ALERTA-VOZ.txt"      # viaja junto a voz.wav para que el aviso no se quede en un registro


def elegir(clave=None, genero=None):
    """Voz pedida por nombre; si no, la primera de la lista (del genero pedido, si lo hay)."""
    if clave:
        for v in VOCES:
            if v["clave"] == clave:
                if genero and v["genero"] and v["genero"] != genero:
                    raise SystemExit(f"la voz {clave} es de {v['genero']}, se pidio {genero}")
                return v
        raise SystemExit(f"voz desconocida: {clave} (mira --lista)")
    return next(v for v in VOCES if not genero or v["genero"] == genero)


def rutas(motor):
    """(clave de config, variable de entorno, es_carpeta) necesarias para cada motor."""
    return {"qwen-custom": [("audio_cpp_voz_cli", False), ("qwen_customvoice_dir", True)],
            "qwen-design": [("audio_cpp_voz_cli", False), ("qwen_voicedesign_dir", True)],
            "chatterbox": [("chatterbox_python", False), ("chatterbox_model_dir", True), ("chatterbox_pkuseg_dir", True)]}.get(motor, [])


def ruta(clave):
    return config_valor(clave, "VEA_" + clave.upper()) or f"<{clave}>"


def faltantes(v):
    m = v["motor"]
    if m == "kokoro":
        return [p for p in (KOKORO_PY, voz_local.MODEL, voz_local.VOICES) if not os.path.exists(p)]
    return [f"{c} ({ruta(c)})" for c, _ in rutas(m) if not os.path.exists(ruta(c))]


def parrafos(chunks):
    """[(frase, pausa)] -> [(texto del parrafo, pausa antes)]: Qwen se genera por bloques mas largos que una frase."""
    out = []
    for texto, gap in chunks:
        if not out or gap >= voz_local.GAP_PARA:
            out.append([texto, gap])
        else:
            out[-1][0] += " " + texto
    return [(t, g) for t, g in out]


def bloques(v, chunks):
    if v["motor"] == "qwen-design":            # una sola llamada: cada llamada vuelve a "disenar" la voz
        return [(" ".join(t for t, _ in chunks), 0.0)]
    if v["motor"] == "qwen-custom":
        return parrafos(chunks)
    return chunks                              # chatterbox: frase a frase


def cmd_qwen(v, texto, salida, seed):
    diseno = v["motor"] == "qwen-design"
    cmd = [ruta("audio_cpp_voz_cli"), "--task", "vdes" if diseno else "tts", "--family", "qwen3_tts",
           "--model", ruta("qwen_voicedesign_dir" if diseno else "qwen_customvoice_dir"), "--backend", "cpu",
           "--threads", "2" if diseno else "4", "--text", texto, "--language", "Spanish"]
    cmd += ["--instruct", v["instruct"]] if diseno else ["--speaker", v["speaker"]]
    return cmd + ["--seed", str(seed), "--out", salida, "--metrics"]


def filtro_atempo(v):
    return f"atempo={v['atempo']}" if v.get("atempo") else None


def ff(args):
    r = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y"] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ERROR ffmpeg: " + r.stderr[-400:])


def unir(partes, salida):
    """partes = [(wav pcm16 mono a SR, pausa antes en s)]"""
    with wave.open(salida, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        for p, gap in partes:
            if gap > 0:
                w.writeframes(b"\0\0" * int(gap * SR))
            with wave.open(p, "rb") as x:
                w.writeframes(x.readframes(x.getnframes()))


def huella(*partes):
    return hashlib.sha256(json.dumps(partes, ensure_ascii=False).encode()).hexdigest()[:16]


def plan(v, chunks, out, seed):
    """Lista de bloques con su archivo de cache; no toca el disco."""
    cache = os.path.join(out, "cache")
    items = []
    for texto, gap in bloques(v, chunks):
        h = huella(texto, v["clave"], v.get("instruct"), v.get("speaker"), v.get("exaggeration"), seed)
        items.append({"texto": texto, "pausa": gap, "wav": os.path.join(cache, h + ".raw.wav")})
    return items


def sintetizar_qwen(v, items, seed):
    for i, it in enumerate(items, 1):
        if os.path.exists(it["wav"]):
            print(f"  bloque {i}/{len(items)}: de cache")
            continue
        t = time.monotonic()
        print(f"  bloque {i}/{len(items)}: generando (puede tardar muchos minutos)", flush=True)
        r = subprocess.run(cmd_qwen(v, it["texto"], it["wav"], seed), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode or not os.path.exists(it["wav"]):
            sys.exit("ERROR audio.cpp: " + (r.stderr or r.stdout)[-600:])
        print(f"  bloque {i}: {time.monotonic() - t:.0f} s")


def sintetizar_chatterbox(v, items, seed, out):
    pend = [it for it in items if not os.path.exists(it["wav"])]
    if not pend:
        return
    job = os.path.join(out, "chatterbox-job.json")
    with open(job, "w", encoding="utf-8") as f:
        json.dump({"items": pend, "exaggeration": v["exaggeration"], "cfg_weight": 0.5, "seed": seed,
                   "model_dir": ruta("chatterbox_model_dir"), "pkuseg_dir": ruta("chatterbox_pkuseg_dir"),
                   "hf_home": config_valor("chatterbox_hf_home", "VEA_CHATTERBOX_HF_HOME")}, f, ensure_ascii=False, indent=1)
    r = subprocess.run([ruta("chatterbox_python"), os.path.abspath(__file__), "--chatterbox-job", job])
    if r.returncode:
        sys.exit("ERROR en Chatterbox (ver la salida de arriba)")


def chatterbox_worker(job):
    """Corre DENTRO del entorno de Chatterbox. Sin red: modelos locales."""
    with open(job, encoding="utf-8") as f:
        j = json.load(f)
    if j.get("hf_home"):
        os.environ["HF_HOME"] = j["hf_home"]
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch, soundfile as sf
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    import chatterbox.models.tokenizers.tokenizer as tok

    def segmentador_local(self):                 # sin esto intenta descargar el segmentador (de chino) en la carpeta del usuario
        from spacy_pkuseg import pkuseg
        self.segmenter = pkuseg(model_name=os.path.join(j["pkuseg_dir"], "spacy_ontonotes"))
    tok.ChineseCangjieConverter._init_segmenter = segmentador_local
    torch.set_num_threads(4)
    model = ChatterboxMultilingualTTS.from_local(j["model_dir"], device="cpu")
    for i, it in enumerate(j["items"], 1):
        torch.manual_seed(j["seed"])
        t = time.monotonic()
        x = model.generate(it["texto"], language_id="es", exaggeration=j["exaggeration"], cfg_weight=j["cfg_weight"])
        sf.write(it["wav"], x.squeeze().cpu().numpy(), model.sr, subtype="PCM_16")
        print(f"  frase {i}/{len(j['items'])}: {time.monotonic() - t:.0f} s", flush=True)


def estimar(chunks):
    minutos = sum(len(t.split()) for t, _ in chunks) / 2.5 / 60
    return minutos, {m: round(minutos * f, 1) for m, f in MIN_POR_MIN.items()}


def segundos_de_computo(previo, generados, medido, huella):
    """Si todo salio de la cache, conserva lo que costo generarlo (no lo pisa con la decima de segundo de releerlo),
    solo si el dato anterior es de este mismo audio (huella)."""
    anterior = (previo or {}).get("segundos_de_computo")
    if not generados and anterior and previo.get("huella") == huella:
        return anterior
    return round(medido, 1)



def comparar_guion(texto, palabras):
    """Detecta omisiones y palabras adicionales; Whisper puede equivocarse, requiere escucha."""
    tokens, _, _ = align_script.parse_script(texto)
    esperado = [w for t in tokens for w in t["spoken"]]
    oido = []
    for p in palabras:
        oido.extend(align_script.expand_digits(p["w"]) or ([align_script.fold(p["w"])] if align_script.fold(p["w"]) else []))
    pares = align_script.align(esperado, oido)
    usados = {j for par in pares if par is not None for j in range(par[0], par[1] + 1)}
    return ([w for w, par in zip(esperado, pares) if par is None],
            [w for j, w in enumerate(oido) if j not in usados])


def revisar_transcripcion(guion, final, out, lang):
    codigo = voz_local.alinear(guion, final, out, lang)
    if codigo:
        return 1 if codigo == ALERTA_GUION else codigo
    with open(guion, encoding="utf-8") as f:
        texto = f.read()
    with open(os.path.join(out, "voz-words.json"), encoding="utf-8") as f:
        palabras = json.load(f)[os.path.basename(final)]
    faltan, sobran = comparar_guion(texto, palabras)
    if faltan or sobran:
        aviso = ["ALERTA: Whisper detecto diferencias con el guion; NO ENTREGAR hasta escuchar y corregir.",
                 "No confirmadas: " + (" ".join(faltan) or "ninguna"),
                 "Posibles palabras adicionales: " + (" ".join(sobran) or "ninguna")]
        print("\n".join(aviso))
        with open(os.path.join(out, ARCHIVO_ALERTA), "w", encoding="utf-8") as f:
            f.write("\n".join(aviso) + "\n")
        return ALERTA_GUION
    print("Whisper no detecto diferencias; escuchar igualmente antes de entregar.")
    return 0

def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("guion", nargs="?")
    ap.add_argument("-o", "--out", default="voz")
    ap.add_argument("--voz", help="clave de la voz (--lista)")
    ap.add_argument("--genero", choices=["mujer", "hombre"])
    ap.add_argument("--seed", type=int)
    ap.add_argument("--lang", default="es-419", help="acento de Kokoro y de la alineacion (Whisper recibe 'es')")
    ap.add_argument("--align", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="solo muestra el plan y los comandos")
    ap.add_argument("--estimar", action="store_true")
    ap.add_argument("--lista", action="store_true")
    ap.add_argument("--doctor", action="store_true")
    ap.add_argument("--chatterbox-job", help=argparse.SUPPRESS)
    return ap


def main():
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(errors="replace")
        except Exception:
            pass
    ap = build_parser()
    a = ap.parse_args()
    if a.chatterbox_job:
        return chatterbox_worker(a.chatterbox_job)
    if a.lista or a.doctor:
        for n, v in enumerate(VOCES, 1):
            estado = "por Magnific (gasta creditos)" if v["motor"] == "magnific" else ("lista" if not faltantes(v) else "FALTA " + "; ".join(faltantes(v)))
            print(f"{n:2}. grupo {v['grupo']}  {v['clave']:<22}{v['motor']:<13}{v['genero'] or '-':<8}" + (estado if a.doctor else ""))
        return 0
    if not a.guion:
        ap.error("falta el guion (o usa --lista / --doctor)")
    with open(a.guion, encoding="utf-8") as f:
        chunks = voz_local.spoken_text(f.read())
    if not chunks:
        sys.exit("ERROR: el guion no tiene texto hablado")
    if a.estimar:
        minutos, por_motor = estimar(chunks)
        print(f"~{minutos:.2f} min de narracion; minutos de generacion aproximados: {por_motor}")
        return 0
    v = elegir(a.voz, a.genero)
    if v["motor"] == "magnific":
        print("ElevenLabs va por el MCP de Magnific, no por este script. ANTES de generar: avisa que gasta creditos, consulta el saldo\n"
              "(account_balance), espera el si y usa audio_tts con el guion aprobado. Ver skills/video-voz/SKILL.md.")
        return 3

    meta_path = os.path.join(a.out, "voz-meta.json")
    seed = a.seed
    previo = {}
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            previo = json.load(f)
    if seed is None and previo:
        if previo.get("voz") == v["clave"]:
            seed = previo.get("seed")
    if seed is None:
        seed = random.randrange(1, 2 ** 31)

    final = os.path.join(a.out, "voz.wav")
    if v["motor"] == "kokoro":
        items = []                                # sin bloques propios: voz_local.py lleva su cache
        cmd = [KOKORO_PY, os.path.join(HERE, "voz_local.py"), a.guion, "-o", os.path.join(a.out, "kokoro"), "--voice", v["voice"], "--lang", a.lang]
        if a.dry_run:
            print(subprocess.list2cmdline(cmd))
            print(f"despues: ffmpeg -af {LOUDNORM} -> {final}")
            return 0
    else:
        items = plan(v, chunks, a.out, seed)
        if a.dry_run:
            print(f"voz {v['clave']} ({v['motor']}), semilla {seed}, {len(items)} bloque(s)")
            for it in items:
                if v["motor"] == "chatterbox":
                    print(f"  chatterbox exaggeration={v['exaggeration']} cfg_weight=0.5 es: {it['texto']}")
                else:
                    print("  " + subprocess.list2cmdline(cmd_qwen(v, it["texto"], it["wav"], seed)))
            print(f"despues: {filtro_atempo(v) or 'sin atempo'}, pausas, {LOUDNORM} -> {final}")
            return 0

    falta = faltantes(v)
    if falta:
        otras = [x["clave"] for x in VOCES if x is not v and x["motor"] != "magnific" and (not a.genero or x["genero"] == a.genero) and not faltantes(x)]
        sys.exit(f"ERROR: la voz {v['clave']} no esta disponible en este PC: {'; '.join(falta)}\n"
                 f"Disponibles, en orden: {', '.join(otras) or 'ninguna'}. No se cambia de voz sin decirlo: elige con --voz.")
    os.makedirs(os.path.join(a.out, "cache"), exist_ok=True)
    generados = v["motor"] == "kokoro" or any(not os.path.exists(it["wav"]) for it in items)
    huella = "|".join([v["clave"]] + [os.path.basename(it["wav"]) for it in items])
    t0 = time.monotonic()
    unido = os.path.join(a.out, "cache", "unido.wav")
    if v["motor"] == "kokoro":
        if subprocess.run(cmd).returncode:
            sys.exit("ERROR en voz_local.py")
        unido = os.path.join(a.out, "kokoro", "voz.wav")
    else:
        if v["motor"] == "chatterbox":
            sintetizar_chatterbox(v, items, seed, a.out)
        else:
            sintetizar_qwen(v, items, seed)
        partes = []
        for it in items:
            listo = it["wav"].replace(".raw.wav", ".wav")
            extra = ["-af", filtro_atempo(v)] if filtro_atempo(v) else []
            ff(["-i", it["wav"]] + extra + ["-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", listo])
            partes.append((listo, it["pausa"]))
        unir(partes, unido)
    ff(["-i", unido, "-af", LOUDNORM, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", final])
    if os.path.exists(os.path.join(a.out, ARCHIVO_ALERTA)):          # el aviso era de la toma anterior
        os.remove(os.path.join(a.out, ARCHIVO_ALERTA))
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({"voz": v["clave"], "motor": v["motor"], "seed": None if v["motor"] == "kokoro" else seed,
                   "ajustes": {k: v[k] for k in ("instruct", "speaker", "voice", "atempo", "exaggeration") if k in v},
                   "idioma": a.lang, "huella": huella,
                   "segundos_de_computo": segundos_de_computo(previo, generados, time.monotonic() - t0, huella)}, f, ensure_ascii=False, indent=1)
    print(f"voz.wav ({v['clave']}) -> {final}\nNadie la ha oido: que una persona la escuche antes de usarla.")
    if voz_local.python_con_whisper():
        return revisar_transcripcion(a.guion, final, a.out, a.lang)
    print("AVISO: Whisper no esta disponible; voz sin cotejar. Escuchar y comparar con el guion antes de entregar.")
    return 1 if a.align else 0


if __name__ == "__main__":
    sys.exit(main())
