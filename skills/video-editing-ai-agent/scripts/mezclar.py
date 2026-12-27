#!/usr/bin/env python
"""Mezcla voz, música y efectos sobre un video y entrega un MP4 NUEVO (sub-skills video-voz, video-musica y video-efectos).

Uso:
  python mezclar.py --video imagen.mp4 -o pieza.mp4 [--voz voz.wav --voz-desfase 0.35] [--musica musica.wav]
                    [--efectos efectos.json] [--cues cues.json] [--dry-run]
  Basta una fuente: voz, música o efectos.

Qué hace:
  voz      entra en --voz-desfase. Si el video trae la voz, pásalo también como --voz (su audio NO se conserva solo).
  música   baja mientras hay voz y sube en los huecos (automatización de volumen con rampas, sin sidechain) y lleva un EQ fijo que deja
           sitio a la voz. Usa los tiempos por palabra (--palabras, o guion-words.json / voz-words.json junto a voz.wav), alargados
           mientras la voz siga sonando; si no los hay, los saca de la energía de la voz.
  efectos  --efectos (salida de efectos.py) dice qué archivo y cuándo; con --cues además, el instante lo manda el cue del mismo id.
           Solo --cues: elige las tomas de la biblioteca de la skill. En barridos cae en el cue el pico; en risers, el final; en el
           resto, el ataque.
  salida   video copiado sin recodificar, audio AAC a -16 LUFS con el pico bajo --pico, ambos MEDIDOS en el MP4 ya codificado;
           fundido final de la música; SRT de la voz (--srt, o guion.srt junto a voz.wav) corrido con el mismo desfase; informe JSON.

Nunca sobrescribe. Claude no oye: el informe mide, y que suene bien lo decide una persona.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _entorno import asegurar_numpy  # noqa: E402
asegurar_numpy(__name__)
import numpy as np

from _common import FFMPEG, FFPROBE, measure_loudness, probe_duration  # noqa: E402
import efectos as biblioteca_sfx  # noqa: E402

SR = 48000
REF_VOZ = -16.0              # la voz se lleva a este nivel antes de mezclar; lo demás se coloca respecto a él
REF_MUSICA_SOLA = -22.0      # sin voz: deja a los efectos por encima de la cama antes del ajuste final
EQ_VOZ = "equalizer=f=1800:t=q:w=1:g=-6,equalizer=f=350:t=q:w=1:g=-2"
# pico de cada efecto (dBFS) respecto a la voz en REF_VOZ, por categoría de la biblioteca
PICO_EFECTO = {"impact": -10.0, "transition": -13.0, "ding": -15.0, "riser": -16.0, "glitch": -16.0, "whoosh": -17.0,
               "pop": -18.0, "click": -20.0, "ui-blip": -20.0, "tick": -22.0, "typing": -22.0, "ambience": -26.0}
ATAQUE, SOLTAR = 0.25, 0.45  # s que tarda la música en bajar antes de la voz y en volver después


def db(x):
    return 10 ** (x / 20)


def ffmpeg(args, entrada=None):
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostats"] + args, input=entrada, capture_output=True, timeout=900)
    if r.returncode != 0:
        sys.exit("ERROR: ffmpeg falló:\n" + r.stderr.decode("utf-8", "replace")[-800:])
    return r


def leer_audio(ruta, filtro="anull"):
    """Primera pista de audio como float32 estéreo a 48 kHz."""
    r = ffmpeg(["-v", "error", "-i", ruta, "-map", "0:a:0", "-af", filtro, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


CRUDO = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0"]


def lufs_de(x):
    """LUFS integrado de un arreglo; None si no se puede medir (muy corto o mudo)."""
    r = ffmpeg(CRUDO + ["-af", "ebur128", "-f", "null", "-"], x.astype(np.float32).tobytes())
    v = re.findall(r"I:\s+(-?\d+\.?\d*) LUFS", r.stderr.decode("utf-8", "replace"))  # privacy-scan: ignore (regex del texto de ffmpeg, no es una ruta)
    return float(v[-1]) if v and float(v[-1]) > -69 else None


def sondear(ruta):
    """(duración de la imagen en s, ¿tiene pista de audio?)."""
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "json", ruta], capture_output=True, text=True)
    pistas = json.loads(r.stdout or "{}").get("streams", [])
    video = next((s for s in pistas if s.get("codec_type") == "video"), None)
    if video is None:
        sys.exit(f"ERROR: {ruta} no tiene imagen")
    try:
        dur = float(video.get("duration"))
    except (TypeError, ValueError):
        dur = probe_duration(ruta)
    if dur <= 0:
        sys.exit(f"ERROR: no pude saber la duración de {ruta}")
    return dur, any(s.get("codec_type") == "audio" for s in pistas)


def leer_json(ruta):
    with open(ruta, encoding="utf-8-sig") as f:
        return json.load(f)


# ---------------- voz: tiempos y subtítulos

def leer_palabras(ruta, nombre_voz):
    """[(inicio, fin, texto)] desde voz-words.json, guion-words.json, una lista o {"segments": [...]}."""
    d = leer_json(ruta)
    if isinstance(d, dict):
        if "words" in d:
            d = d["words"]
        elif "segments" in d:
            d = [w for s in d["segments"] for w in (s.get("words") or [s])]
        else:
            d = d.get(nombre_voz) or (next(iter(d.values())) if len(d) == 1 else [])
    out = []
    for w in d:
        s, e = w.get("s", w.get("start")), w.get("e", w.get("end"))
        if s is not None and e is not None:
            out.append((float(s), float(e), str(w.get("text") or w.get("w") or w.get("word") or "").strip()))
    return out


def junto_a(voz, nombres):
    """Primer archivo que exista junto a la voz. Los nombres genéricos de voz.py solo valen si la voz es voz.wav."""
    carpeta, base = os.path.split(os.path.abspath(voz))
    tallo = os.path.splitext(base)[0]
    for n in nombres:
        if "{}" not in n and base.lower() != "voz.wav":
            continue
        ruta = os.path.join(carpeta, n.format(tallo))
        if os.path.exists(ruta):
            return ruta
    return None


def tramos_por_energia(x):
    """Sin tiempos por palabra: tramos donde la voz supera su percentil 95 menos 30 dB (ventanas de 20 ms)."""
    w = SR // 50
    k = len(x) // w
    if not k:
        return []
    r = np.sqrt((x[:k * w].mean(axis=1).reshape(k, w) ** 2).mean(axis=1))
    activo = r > max(float(np.percentile(r, 95)) * db(-30), db(-60))
    bordes = np.flatnonzero(np.diff(np.concatenate(([0], activo.astype(np.int8), [0]))))
    return [(a * w / SR, b * w / SR) for a, b in zip(bordes[::2], bordes[1::2]) if (b - a) * w / SR >= 0.08]


def estirar(palabras, activos):
    """Los tiempos por palabra suelen cortar antes de que la voz calle: cada uno se alarga mientras siga sonando (máx. 0,2 s antes y 0,4 después)."""
    seguidos, out = [], []
    for a, b in activos:                        # un corte de menos de 150 ms es parte de la misma palabra
        if seguidos and a - seguidos[-1][1] < 0.15:
            seguidos[-1][1] = b
        else:
            seguidos.append([a, b])
    for s, e in palabras:
        juntos = [(a, b) for a, b in seguidos if a < e and b > s]
        if juntos:
            s, e = max(s - 0.2, min(s, juntos[0][0])), min(e + 0.4, max(e, juntos[-1][1]))
        out.append((s, e))
    return out


def unir(tramos, dur, hueco_min):
    """Une tramos separados menos de hueco_min (la música no sube entre palabras), también contra el inicio y el final."""
    out = []
    for s, e in sorted(tramos):
        s, e = max(0.0, s), min(dur, e)
        if e <= s:
            continue
        if out and s - out[-1][1] < hueco_min:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    if out and out[0][0] < hueco_min:
        out[0][0] = 0.0
    if out and dur - out[-1][1] < hueco_min:
        out[-1][1] = dur
    return [(s, e) for s, e in out]


def curva_musica(t, tramos, g_voz, g_hueco):
    """Ganancia (dB) de la música en cada instante: g_voz dentro de los tramos, g_hueco fuera, con rampas."""
    habla = np.zeros(len(t), np.float32)            # 0 = hueco, 1 = voz
    for s, e in tramos:
        habla = np.maximum(habla, np.interp(t, [s - ATAQUE, s, e, e + SOLTAR], [0, 1, 1, 0]).astype(np.float32))
    return g_hueco + (g_voz - g_hueco) * habla


def correr_srt(texto, desfase):
    """Suma `desfase` segundos a las marcas de las líneas con -->."""
    def marca(m):
        h, mi, s, ms = m.groups()
        t = max(0, round((int(h) * 3600 + int(mi) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000 + desfase) * 1000))
        return f"{t // 3600000:02d}:{t // 60000 % 60:02d}:{t // 1000 % 60:02d},{t % 1000:03d}"
    return "\n".join(re.sub(r"(\d+):(\d\d):(\d\d)[,.](\d{1,3})", marca, l) if "-->" in l else l for l in texto.splitlines()) + "\n"


# ---------------- efectos

def plan_efectos(ruta_efectos, ruta_cues, semilla, avisos):
    """Lista de {t, id, categoria, ruta, pico_db} a partir de efectos.json y/o cues.json."""
    cues = None
    if ruta_cues:
        from sync_audit import load_cues
        cues = load_cues(ruta_cues, 30.0)
    if ruta_efectos:
        d = leer_json(ruta_efectos)
        lista = d if isinstance(d, list) else d.get("efectos", [])
        propia = None if isinstance(d, list) else d.get("biblioteca")
        base = os.path.dirname(os.path.abspath(ruta_efectos))
        if cues is not None:
            por_id = {c["id"]: c["t"] for c in cues}
            sueltos = [str(e.get("id")) for e in lista if e.get("id") not in por_id]
            if sueltos:
                avisos.append(f"efectos sin cue con su id (conservan su instante): {', '.join(sueltos)}")
            lista = [dict(e, t=por_id.get(e.get("id"), e.get("t"))) for e in lista]
            faltan = sorted(set(por_id) - {e.get("id") for e in lista})
            if faltan:
                avisos.append(f"cues sin efecto en efectos.json: {', '.join(faltan)}")
    else:
        lista, sin = biblioteca_sfx.elegir(cues, seed=semilla)
        propia, base = None, biblioteca_sfx.BIBLIOTECA
        if sin:
            avisos.append(f"cues sin sonido (tipo fuera de la biblioteca): {', '.join(str(c['id']) for c in sin)}")
    mapa = biblioteca_sfx.manifest()["category_map"]
    out = []
    for e in lista:
        nombre = e.get("archivo")
        carpetas = [os.path.join(base, propia)] if propia else []
        carpetas += [base, biblioteca_sfx.BIBLIOTECA]
        ruta = next((p for p in (os.path.join(c, nombre or "") for c in carpetas) if nombre and os.path.isfile(p)), None)
        if ruta is None or e.get("t") is None:
            sys.exit(f"ERROR: efecto sin archivo o sin instante: {e.get('id') or nombre}")
        cat = e.get("categoria") or mapa.get(e.get("type", ""), e.get("type", ""))
        out.append({"t": float(e["t"]), "id": e.get("id"), "categoria": cat, "archivo": nombre, "ruta": ruta,
                    "pico_db": float(e.get("pico_db", PICO_EFECTO.get(cat, -18.0)))})
    return sorted(out, key=lambda e: e["t"])


def punto_de_golpe(x, categoria):
    """Muestra del efecto que debe caer en el cue."""
    env = np.abs(x).max(axis=1)
    if categoria == "ambience":
        return 0
    if categoria in ("whoosh", "transition"):
        k = SR // 100
        return int(np.convolve(env, np.ones(k) / k, mode="same").argmax())
    sobre = np.flatnonzero(env >= env.max() * db(-24))
    return int(sobre[-1] + SR * 0.05) if categoria == "riser" else int(sobre[0])


def poner(bus, x, ini):
    a = max(0, ini)
    x = x[a - ini:]
    n = min(len(x), len(bus) - a)
    if n > 0:
        bus[a:a + n] += x[:n]


def fundir(x, entrada=0.0, salida=0.0):
    for seg, al_final in ((entrada, False), (salida, True)):
        k = min(int(seg * SR), len(x))
        if k:
            rampa = np.linspace(0, 1, k, dtype=np.float32)[:, None]
            if al_final:
                x[-k:] *= rampa[::-1]
            else:
                x[:k] *= rampa
    return x


# ---------------- medidas

def voz_sobre_fondo(voz, fondo, palabras, aviso_db):
    """Separación voz/fondo en ventanas de 100 ms con voz (> -40 dBFS) y tramos de 0,2 s o más donde casi no sobresale."""
    w = SR // 10
    k = len(voz) // w

    def rms(x):
        return np.sqrt((x[:k * w].mean(axis=1).reshape(k, w) ** 2).mean(axis=1) + 1e-12)
    rv, rf = rms(voz), rms(fondo)
    habla = rv > db(-40)
    if not habla.any() or float(rf[habla].max()) < db(-90):
        return None, []
    sep = 20 * np.log10(rv / rf)
    tramos = []
    for i in np.flatnonzero(habla & (sep < aviso_db)):
        if tramos and i - tramos[-1][1] <= 2:
            tramos[-1][1] = i
        else:
            tramos.append([i, i])
    tapados = []
    for a, b in tramos:
        if b - a < 1:
            continue
        desde, hasta = round(float(a) * 0.1, 1), round(float(b + 1) * 0.1, 1)
        tapados.append({"desde_s": desde, "hasta_s": hasta, "minimo_db": round(float(sep[a:b + 1][habla[a:b + 1]].min()), 1),
                        "palabras": " ".join(t for s, e, t in palabras if s < hasta and e > desde)})
    return {"mediana_db": round(float(np.median(sep[habla])), 1), "p10_db": round(float(np.percentile(sep[habla], 10)), 1)}, tapados


# ---------------- salida

def codificar(video, x, dur, ganancia, techo_db, destino):
    """Ganancia fija + limitador sobremuestreado + AAC; la imagen se copia."""
    limite = min(1.0, max(0.0625, db(techo_db)))
    extra = ["-movflags", "+faststart"] if destino.lower().endswith((".mp4", ".mov", ".m4v")) else []
    ffmpeg(["-v", "error", "-y"] + CRUDO + ["-i", video, "-map", "1:v:0", "-map", "0:a:0", "-af",
            f"volume={ganancia:.2f}dB,aresample=192000,alimiter=limit={limite:.4f}:attack=3:release=60:level=false,aresample={SR}",
            "-c:v", "copy", "-c:a", "aac", "-aac_tns", "0", "-b:a", "192k", "-ar", str(SR), "-t", f"{dur:.4f}"] + extra + [destino],
           x.astype(np.float32).tobytes())


def entregar(video, x, dur, objetivo, pico_max, tmp, ext, avisos):
    """Codifica y mide hasta que el MP4 cumpla el pico (obligatorio) y el nivel (±0,3 LU)."""
    if objetivo is None:
        ganancia = -6.0 - 20 * float(np.log10(max(float(np.abs(x).max()), 1e-6)))
    else:
        medido = lufs_de(x)
        if medido is None:
            sys.exit("ERROR: la mezcla está muda o es demasiado corta para medirla")
        ganancia = objetivo - medido
    techo, mejor = pico_max - 0.7, None
    for i in range(6):
        ruta = os.path.join(tmp, f"salida{i}{ext}")
        codificar(video, x, dur, ganancia, techo, ruta)
        lufs, pico = measure_loudness(ruta)
        if pico is None:
            sys.exit("ERROR: no pude medir el pico del MP4 codificado")
        falta = 0.0 if objetivo is None or lufs is None else objetivo - lufs
        if pico <= pico_max and (mejor is None or abs(falta) < mejor[0]):
            mejor = (abs(falta), ruta, lufs, pico, ganancia)
        if pico <= pico_max and abs(falta) <= 0.3:
            break
        if pico > pico_max:
            techo -= pico - pico_max + 0.2
        ganancia = min(ganancia + falta, 40.0)
    if mejor is None:
        sys.exit(f"ERROR: no conseguí dejar el pico bajo {pico_max} dBTP; no se escribió nada")
    error, ruta, lufs, pico, ganancia = mejor
    if error > 0.5:
        avisos.append(f"el nivel quedó en {lufs} LUFS (objetivo {objetivo}): el limitador no da para más sin pasarse del pico")
    return ruta, lufs, pico, ganancia


def copiar_nuevo(origen, destino):
    with open(origen, "rb") as f, open(destino, "xb") as g:
        shutil.copyfileobj(f, g)


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", help="la imagen; se copia sin recodificar")
    ap.add_argument("-o", "--salida", help="MP4/MOV/MKV nuevo")
    ap.add_argument("--voz")
    ap.add_argument("--voz-desfase", type=float, default=0.0, help="segundo del video en que empieza el archivo de voz")
    ap.add_argument("--palabras", help="tiempos por palabra, relativos al archivo de voz")
    ap.add_argument("--srt", help="SRT de la voz, relativo al archivo de voz")
    ap.add_argument("--musica")
    ap.add_argument("--efectos", help="efectos.json de efectos.py")
    ap.add_argument("--cues", help="cues.json de la imagen")
    ap.add_argument("--seed", type=int, default=1, help="toma de efectos cuando solo hay --cues")
    ap.add_argument("--bajo-voz", type=float, default=15.0, help="LU de la música bajo la voz mientras se habla")
    ap.add_argument("--en-huecos", type=float, default=9.0, help="LU de la música bajo la voz en los huecos")
    ap.add_argument("--hueco-min", type=float, default=0.8, help="pausas más cortas que esto no suben la música")
    ap.add_argument("--sin-eq", action="store_true", help="no recortar la banda de la voz en la música")
    ap.add_argument("--efectos-db", type=float, default=0.0, help="subir o bajar todos los efectos")
    ap.add_argument("--fundido", type=float, default=1.2, help="fundido final de la música (s)")
    ap.add_argument("--lufs", type=float, default=-16.0)
    ap.add_argument("--pico", type=float, default=-1.5, help="pico verdadero máximo del MP4 (dBTP)")
    ap.add_argument("--aviso-db", type=float, default=3.0, help="avisa donde la voz sobresale menos que esto")
    ap.add_argument("--informe", help="JSON (por defecto <salida>.mezcla.json)")
    ap.add_argument("--pistas", help="carpeta donde dejar voz, música y efectos por separado (WAV)")
    ap.add_argument("--dry-run", action="store_true", help="muestra el plan sin escribir nada")
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    if not a.video or not a.salida:
        sys.exit("ERROR: faltan --video y -o")
    if not (a.voz or a.musica or a.efectos or a.cues):
        sys.exit("ERROR: indica al menos una fuente: --voz, --musica, --efectos o --cues")
    for p in (a.video, a.voz, a.musica, a.efectos, a.cues, a.palabras, a.srt):
        if p and not os.path.isfile(p):
            sys.exit("ERROR: no existe " + p)
    if a.voz_desfase < 0:
        sys.exit("ERROR: --voz-desfase no puede ser negativo (cortaría el principio de la voz)")
    tallo, ext = os.path.splitext(a.salida)
    if ext.lower() not in (".mp4", ".mov", ".m4v", ".mkv"):
        sys.exit("ERROR: la salida debe ser .mp4, .mov, .m4v o .mkv")

    avisos = []
    dur, trae_audio = sondear(a.video)
    n = int(round(dur * SR))
    bus = {k: np.zeros((n, 2), np.float32) for k in ("voz", "musica", "efectos")}
    if trae_audio and not (a.voz and os.path.samefile(a.voz, a.video)):
        avisos.append("el video traía audio y NO se incluyó; si es la voz, pásalo también como --voz")

    # --- voz
    palabras, tramos, fuente_tiempos, srt, info_voz = [], [], None, None, None
    if a.voz:
        x = leer_audio(a.voz)
        largo = len(x) / SR
        nivel = lufs_de(x)
        if nivel is None:
            sys.exit("ERROR: la voz está muda o es demasiado corta")
        x *= db(REF_VOZ - nivel)
        ruta = a.palabras or junto_a(a.voz, ["guion-words.json", "{}-words.json"])
        if ruta:
            palabras = leer_palabras(ruta, os.path.basename(a.voz))
            if not palabras or max(e for _, e, _ in palabras) > largo + 0.5:
                avisos.append(f"{os.path.basename(ruta)} no cuadra con la voz: se usan los tiempos por energía")
                palabras = []
            elif os.path.getmtime(ruta) < os.path.getmtime(a.voz) - 2:
                avisos.append(f"{os.path.basename(ruta)} es más antiguo que la voz: comprueba que sea de esta toma")
        fuente_tiempos = os.path.basename(ruta) if palabras else "energía de la voz"
        activos = tramos_por_energia(x)
        base = estirar([(s, e) for s, e, _ in palabras], activos) if palabras else activos
        palabras = [(s + a.voz_desfase, e + a.voz_desfase, t) for s, e, t in palabras]
        tramos = unir([(s + a.voz_desfase, e + a.voz_desfase) for s, e in base], dur, a.hueco_min)
        fin = a.voz_desfase + max((e for _, e in base), default=largo)
        if fin > dur + 0.05:
            avisos.append(f"la voz termina en {fin:.2f} s y el video en {dur:.2f} s: se corta")
        poner(bus["voz"], fundir(x, 0.01, 0.03), int(round(a.voz_desfase * SR)))
        srt = a.srt or junto_a(a.voz, ["{}.srt", "guion.srt"])
        info_voz = {"archivo": os.path.basename(a.voz), "desfase_s": a.voz_desfase, "lufs_original": nivel, "tiempos": fuente_tiempos,
                    "tramos_s": [[round(s, 2), round(e, 2)] for s, e in tramos]}
    elif a.srt:
        avisos.append("--srt sin --voz: no se escribe subtítulo")

    # --- música
    info_musica = None
    if a.musica:
        x = leer_audio(a.musica)
        nivel = lufs_de(x[:n])
        if nivel is None:
            avisos.append("la música está muda: se omite")
        else:
            if a.voz and not a.sin_eq:
                x = leer_audio(a.musica, EQ_VOZ)
            x = x[:n]
            corta = len(x) < n - SR // 20
            if corta:
                avisos.append(f"la música acaba en {len(x) / SR:.2f} s y el video dura {dur:.2f} s: el final queda sin música")
            fundir(x, 0.05, a.fundido)
            t = np.arange(len(x)) / SR
            if a.voz:
                g_voz, g_hueco = REF_VOZ - a.bajo_voz - nivel, REF_VOZ - a.en_huecos - nivel
                x *= db(curva_musica(t, tramos, g_voz, g_hueco))[:, None]
            else:
                g_voz = g_hueco = REF_MUSICA_SOLA - nivel
                x *= db(g_hueco)
            poner(bus["musica"], x, 0)
            info_musica = {"archivo": os.path.basename(a.musica), "lufs_original": nivel, "ganancia_con_voz_db": round(g_voz, 1),
                           "ganancia_en_huecos_db": round(g_hueco, 1), "eq_para_la_voz": bool(a.voz and not a.sin_eq)}

    # --- efectos
    info_efectos = []
    if a.efectos or a.cues:
        for e in plan_efectos(a.efectos, a.cues, a.seed, avisos):
            if not 0 <= e["t"] < dur:
                avisos.append(f"efecto fuera del video, se omite: {e['id'] or e['archivo']} en {e['t']:.2f} s")
                continue
            x = leer_audio(e["ruta"])
            if not len(x) or float(np.abs(x).max()) <= 0:
                avisos.append(f"efecto mudo, se omite: {e['archivo']}")
                continue
            golpe = punto_de_golpe(x, e["categoria"])
            pico = e["pico_db"] + a.efectos_db
            x *= db(pico) / float(np.abs(x).max())
            poner(bus["efectos"], fundir(x, 0.01, 0.01), int(round(e["t"] * SR)) - golpe)
            info_efectos.append({"t": round(e["t"], 3), "id": e["id"], "categoria": e["categoria"], "archivo": e["archivo"],
                                 "pico_db": pico, "golpe_en_archivo_ms": round(golpe / SR * 1000, 1)})

    # --- plan
    salida_srt = tallo + ".srt" if srt else None
    informe = a.informe or tallo + ".mezcla.json"
    pistas = [k for k in bus if np.abs(bus[k]).max() > 0]
    if not pistas:
        sys.exit("ERROR: no queda nada que mezclar")
    rutas_pistas = {k: os.path.join(a.pistas, k + ".wav") for k in pistas} if a.pistas else {}
    nuevos = [a.salida, informe] + ([salida_srt] if salida_srt else []) + list(rutas_pistas.values())
    normalizadas = [os.path.normcase(os.path.realpath(p)) for p in nuevos]
    if len(set(normalizadas)) != len(normalizadas):
        sys.exit("ERROR: dos salidas apuntan al mismo archivo; usa nombres distintos")
    for p in nuevos:
        if os.path.exists(p):
            sys.exit(f"ERROR: ya existe {p}; no se sobrescribe, usa otro nombre")

    if a.dry_run:
        print(f"PLAN (no se escribe nada): video {dur:.2f} s, pistas: {', '.join(pistas)}")
        if info_voz:
            print(f"  voz: desde {a.voz_desfase:.2f} s; tiempos de {fuente_tiempos}; habla en {info_voz['tramos_s']}")
        if info_musica:
            print(f"  música: {info_musica['ganancia_con_voz_db']:+.1f} dB con voz, {info_musica['ganancia_en_huecos_db']:+.1f} dB en los huecos")
        for e in info_efectos:
            print(f"  efecto {e['t']:6.2f} s  {e['categoria']:<10} {e['pico_db']:+.0f} dB  {e['archivo']}")
        for av in avisos:
            print("  AVISO:", av)
        print("  escribiría:", ", ".join(nuevos))
        return 0

    for p in nuevos:
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    mezcla = bus["voz"] + bus["musica"] + bus["efectos"]
    fundir(mezcla, salida=0.05)
    objetivo = a.lufs if a.voz or info_musica else None
    if objetivo is None:
        avisos.append("solo efectos: son golpes sueltos y no se llevan a un LUFS; el más fuerte queda cerca de -6 dBFS")
    sep, tapados = voz_sobre_fondo(bus["voz"], bus["musica"] + bus["efectos"], palabras, a.aviso_db) if a.voz else (None, [])
    for m in tapados:
        avisos.append(f"la voz casi no sobresale de {m['desde_s']} a {m['hasta_s']} s ({m['minimo_db']} dB)"
                      + (f": «{m['palabras']}»" if m["palabras"] else ""))

    with tempfile.TemporaryDirectory(prefix="mezclar_") as tmp:
        ruta, lufs, pico, ganancia = entregar(a.video, mezcla, dur, objetivo, a.pico, tmp, ext, avisos)
        rep = {"salida": a.salida, "duracion_s": round(dur, 3), "lufs": lufs, "pico_dbtp": pico, "objetivo_lufs": objetivo,
               "pico_maximo_dbtp": a.pico, "ganancia_final_db": round(ganancia, 2), "fundido_musica_s": a.fundido,
               "voz_sobre_fondo": sep, "tramos_voz_tapada": tapados, "voz": info_voz, "musica": info_musica, "efectos": info_efectos,
               "srt": salida_srt, "avisos": avisos,
               "notas": "voz sobre fondo medida en las pistas, antes del limitador; nadie ha escuchado la mezcla"}
        copiar_nuevo(ruta, a.salida)
    if salida_srt:
        with open(srt, encoding="utf-8-sig") as f:
            corrido = correr_srt(f.read(), a.voz_desfase)
        with open(salida_srt, "x", encoding="utf-8") as f:
            f.write(corrido)
    for k, p in rutas_pistas.items():
        ffmpeg(["-v", "error", "-n"] + CRUDO + ["-c:a", "pcm_f32le", p], bus[k].tobytes())
    with open(informe, "x", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)

    print(f"mezcla ({', '.join(pistas)}) -> {a.salida}")
    print(f"  {lufs} LUFS, pico {pico} dBTP (máximo {a.pico}), medidos en el archivo entregado")
    if sep:
        print(f"  voz sobre el fondo: mediana {sep['mediana_db']} dB, p10 {sep['p10_db']} dB")
    if salida_srt:
        print(f"  subtítulos corridos {a.voz_desfase:+.2f} s -> {salida_srt}")
    print(f"  informe -> {informe}")
    for av in avisos:
        print("  AVISO:", av)
    print("NO VERIFICADO: que suene bien y que se entienda; que lo escuche una persona.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
