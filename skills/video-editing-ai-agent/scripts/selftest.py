#!/usr/bin/env python
"""Prueba automatica de la skill (v1.3): crea un video SINTETICO con ffmpeg y comprueba cada script.

Uso:
  python selftest.py                 # rapida (~30 s, sin red, sin Whisper)
  python selftest.py --speech        # + voz sintetica de Windows (SAPI) para validar el VAD con habla real
  python selftest.py --whisper       # + transcripcion con faster-whisper (necesita --speech; descarga/usa el modelo local)
  python selftest.py --network       # + fetch_reference.py info contra una URL publica (necesita internet)
  python selftest.py --hyperframes   # + requisitos de HyperFrames (Node>=22, navegador headless); NO renderiza
  python selftest.py --keep          # conserva la carpeta temporal para inspeccionar
Sale con codigo 1 si algo falla. Tambien sirve de "doctor" tras instalar la skill en otra maquina.

Incluye pruebas de REGRESION de fallos reales ya corregidos:
  - fetch_reference: commonpath entre discos distintos (C: vs D:) no debe lanzar excepcion;
  - fetch_reference: el codigo 101 de yt-dlp (--max-downloads) es exito;
  - video_understand: debe avisar si el audio es mas corto que el video;
  - cut_dip: un corte directo da hueco 0 % y un corte con negro intermedio da hueco alto.
"""
import argparse, contextlib, glob, importlib, io, json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _common import FFMPEG, FFPROBE, measure_loudness, probe_duration  # noqa: E402

RESULTS = []


def check(name, fn):
    t = time.time()
    try:
        ok, detail = fn()
    except Exception as e:  # noqa
        ok, detail = False, f"{type(e).__name__}: {e}"
    RESULTS.append((name, ok, detail, time.time() - t))
    print(f"  {'OK  ' if ok else 'FALLA'}  {name:<52} {detail}"[:200])
    return ok


def run(args, timeout=None, **kw):
    """Como subprocess.run, pero si vence el tiempo mata TODO el arbol de procesos (taskkill /T): un ffmpeg hijo no debe quedar huerfano."""
    p = subprocess.Popen([sys.executable] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **kw)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        out, err = p.communicate()
        return subprocess.CompletedProcess(p.args, 124, out or "", (err or "") + "\nTIMEOUT: arbol de procesos cerrado")
    return subprocess.CompletedProcess(p.args, p.returncode, out, err)


def ff(args):
    return subprocess.run([FFMPEG, "-v", "error", "-y"] + args, capture_output=True, text=True)


def build_media(tmp):
    """base.mp4: rojo 2 s -> azul 2 s -> testsrc 2 s (cortes secos en 2.0 y 4.0), audio seno 6 s.
    gap.mp4: rojo 2 s -> NEGRO 0.3 s -> azul 2 s (hueco intermedio).  short_audio.mp4: base con solo 3 s de audio."""
    s = "320x240"
    base = os.path.join(tmp, "base.mp4")
    r = ff(["-f", "lavfi", "-i", f"color=c=red:s={s}:r=30:d=2", "-f", "lavfi", "-i", f"color=c=blue:s={s}:r=30:d=2",
            "-f", "lavfi", "-i", f"testsrc=s={s}:r=30:d=2", "-f", "lavfi", "-i", "sine=f=440:d=6:sample_rate=16000",
            "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]", "-map", "[v]", "-map", "3:a",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", base])
    gap = os.path.join(tmp, "gap.mp4")
    ff(["-f", "lavfi", "-i", f"color=c=red:s={s}:r=30:d=2", "-f", "lavfi", "-i", f"color=c=black:s={s}:r=30:d=0.3",
        "-f", "lavfi", "-i", f"color=c=blue:s={s}:r=30:d=2", "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]",
        "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", gap])
    short = os.path.join(tmp, "short_audio.mp4")
    ff(["-i", base, "-c:v", "copy", "-af", "atrim=0:3", "-c:a", "aac", short])
    return base, gap, short, r.returncode == 0 and os.path.exists(base)


# ---------------- audio (sub-skills video-voz, video-musica, video-efectos): ninguna de estas pruebas genera audio

def t_voz_idioma():
    vl = importlib.import_module("voz_local")
    lang = vl.build_parser().parse_args(["g.txt"]).lang
    cmd = vl.cmd_transcribir("py", "voz.wav", lang, "w.json")
    pasado = cmd[cmd.index("--lang") + 1]
    return lang == "es-419" and pasado == "es" and vl.whisper_lang("es") == "es", f"Kokoro {lang}; Whisper recibe {pasado}"


def t_voz_python_whisper():
    vl = importlib.import_module("voz_local")
    elegido = vl.python_con_whisper(["base", "venv"], tiene=lambda p: p == "venv")
    ninguno = vl.python_con_whisper(["base"], tiene=lambda p: False)
    return elegido == "venv" and ninguno is None and bool(vl.candidatos_whisper()), f"base sin faster-whisper -> {elegido}; ninguno -> {ninguno}"


def t_numpy_relanza():
    e = importlib.import_module("_entorno")
    llamadas = []
    def lanzar(cmd, env=None):
        llamadas.append((cmd, env))
        return 7
    previo = os.environ.pop("VEA_REEJECUTADO", None)
    try:
        e.asegurar_numpy("__main__", tiene=True, lanzar=lanzar)
        e.asegurar_numpy("sync_audit", tiene=False, lanzar=lanzar)      # importado: no relanza
        codigo = None
        try:
            e.asegurar_numpy("__main__", tiene=False, lanzar=lanzar)
        except SystemExit as x:
            codigo = x.code
    finally:
        if previo is not None:
            os.environ["VEA_REEJECUTADO"] = previo
    if not e.python_del_entorno():
        return codigo is None and not llamadas, "sin entorno de voz en este PC: no relanza"
    ok = codigo == 7 and len(llamadas) == 1 and llamadas[0][0][0] == e.python_del_entorno() and llamadas[0][1]["VEA_REEJECUTADO"] == "1"
    return ok, "sin numpy se relanza una vez con el entorno de voz"


def t_voz_computo():
    v = importlib.import_module("voz")
    previo = {"segundos_de_computo": 189.0, "huella": "a"}
    f = v.segundos_de_computo
    ok = (f(previo, False, 0.3, "a") == 189.0 and f(previo, True, 12.04, "a") == 12.0
          and f(previo, False, 0.3, "b") == 0.3 and f({}, False, 0.3, "a") == 0.3)
    return ok, "de cache conserva 189 s solo si es el mismo audio; si no, anota lo medido"


def t_voz_orden():
    v = importlib.import_module("voz")
    orden = [x["clave"] for x in v.VOCES]
    ryan, narr = v.elegir("ryan"), v.elegir()
    cmd_r, cmd_n = v.cmd_qwen(ryan, "hola", "a.wav", 7), v.cmd_qwen(narr, "hola", "b.wav", 7)
    ok = (narr["clave"] == "narradora" and v.elegir(genero="mujer")["clave"] == "narradora" and v.elegir(genero="hombre")["clave"] == "ryan"
          and orden.index("chatterbox-serena") < orden.index("dora") < orden.index("elevenlabs") and not any("santa" in x or "piper" in x for x in orden)
          and ryan["atempo"] == 1.3 and cmd_r[cmd_r.index("--speaker") + 1] == "Ryan" and "--seed" in cmd_r
          and cmd_n[cmd_n.index("--task") + 1] == "vdes" and "--instruct" in cmd_n)
    return ok, f"sin genero {narr['clave']}; hombre {v.elegir(genero='hombre')['clave']}; {len(orden)} voces"


def t_voz_bloques():
    v = importlib.import_module("voz")
    chunks = v.voz_local.spoken_text("Uno. Dos.\n\nTres.\n")
    n = {k: len(v.bloques(v.elegir(k), chunks)) for k in ("narradora", "ryan", "chatterbox-serena")}
    return n == {"narradora": 1, "ryan": 2, "chatterbox-serena": 3}, f"bloques {n} (diseñada: una sola llamada)"


def t_voz_kokoro():
    v = importlib.import_module("voz")
    tmp = tempfile.mkdtemp(prefix="vea_kok_")
    previo = (v.faltantes, v.ff, v.subprocess.run, sys.argv, v.voz_local.python_con_whisper)
    try:
        guion = os.path.join(tmp, "g.txt")
        with open(guion, "w", encoding="utf-8") as f:
            f.write("Hola.\n")
        v.faltantes, v.ff = (lambda voz: []), (lambda args: None)
        v.subprocess.run = lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0)
        v.voz_local.python_con_whisper = lambda: None
        sys.argv = ["voz.py", guion, "-o", os.path.join(tmp, "out"), "--voz", "dora"]
        with contextlib.redirect_stdout(io.StringIO()):
            codigo = v.main()
        with open(os.path.join(tmp, "out", "voz-meta.json"), encoding="utf-8") as f:
            meta = json.load(f)
    finally:
        v.faltantes, v.ff, v.subprocess.run, sys.argv, v.voz_local.python_con_whisper = previo
        shutil.rmtree(tmp, ignore_errors=True)
    return codigo == 0 and meta["voz"] == "dora", "voz.py con dora llega hasta voz-meta.json (sin generar audio)"


def t_musica_revision():
    m = importlib.import_module("musica")
    err = ("  Duration: 00:00:20.00, bitrate: 1\n[x] silence_start: 15.596\n[x] silence_end: 20 | silence_duration: 4.404\n"
           "[x] Summary:\n\n    I:         -13.9 LUFS\n    Peak:        0.2 dBFS\n")
    ini, fin, prob = m.diagnostico(m.interpretar(err), 20.0)
    ok = ini == 0.0 and abs(fin - 15.596) < 0.01 and any("cola muda" in p for p in prob) and any("pico" in p for p in prob) and any("utiles" in p for p in prob)
    return ok, f"util {ini}-{fin:.1f} s; {len(prob)} problemas (caso real de ACE-Step)"


def t_musica_memoria():
    m = importlib.import_module("musica")
    tmp = tempfile.mkdtemp(prefix="vea_mem_")
    previo = os.environ.get("VEA_MEMORY_DIR")
    os.environ["VEA_MEMORY_DIR"] = tmp
    try:
        args = ["recordar", "--motor", "claude", "--pieza", "p", "--estado", "aprobada", "--cita"]
        try:
            m.recordar(m.build_parser().parse_args(args + [" "]))
            sin_cita = False
        except SystemExit:
            sin_cita = True
        m.recordar(m.build_parser().parse_args(args + ["me gusta"]))
        filas = m.leer_memoria("claude")
    finally:
        os.environ.pop("VEA_MEMORY_DIR") if previo is None else os.environ.__setitem__("VEA_MEMORY_DIR", previo)
        shutil.rmtree(tmp, ignore_errors=True)
    return sin_cita and len(filas) == 1 and filas[0]["cita"] == "me gusta", "sin cita no se guarda; con cita queda 1 pieza"


def t_efectos():
    e = importlib.import_module("efectos")
    el, sin = e.elegir([{"t": i, "type": "appear"} for i in range(6)] + [{"t": 9, "type": "cursor"}])
    archivos = [x["archivo"] for x in el]
    ok = len(el) == 6 and len(sin) == 1 and all(a != b for a, b in zip(archivos, archivos[1:])) and all(x["licencia"].startswith("CC0") for x in el)
    return ok, f"{len(set(archivos))} tomas distintas en 6 cues; 'cursor' sin sonido"


# ---------------- mezclar.py (material sintetico; necesita numpy en algun python, como sync_audit)

def _mz_material(tmp):
    """Video mudo de 6 s, voz de dos tramos (0-1 s y 2.5-3.3 s del archivo), musica continua, palabras, SRT, cues."""
    r = lambda n: os.path.join(tmp, n)
    ff(["-f", "lavfi", "-i", "testsrc=s=320x240:r=30:d=6", "-c:v", "libx264", "-pix_fmt", "yuv420p", r("video.mp4")])
    ff(["-f", "lavfi", "-i", "sine=f=220:d=3.3:sample_rate=24000", "-af", "volume='0.6*(lt(t,1)+gt(t,2.5))':eval=frame", "-ac", "1", r("voz.wav")])
    ff(["-f", "lavfi", "-i", "anoisesrc=d=6:c=pink:a=0.3:seed=3:r=48000", "-ac", "2", r("musica.wav")])
    with open(r("voz-words.json"), "w", encoding="utf-8") as f:
        json.dump({"voz.wav": [{"s": 0.0, "e": 1.0, "w": "uno"}, {"s": 2.5, "e": 3.3, "w": "dos"}]}, f)
    with open(r("guion.srt"), "w", encoding="utf-8") as f:
        f.write("1\n00:00:00,000 --> 00:00:01,000\nuno\n\n2\n00:00:02,500 --> 00:00:03,300\ndos\n")
    with open(r("cues.json"), "w", encoding="utf-8") as f:
        json.dump([{"t": 2.0, "type": "appear", "id": "a"}, {"t": 4.8, "type": "reveal", "id": "b"}], f)
    return r


def _mz(args):
    return run([os.path.join(HERE, "mezclar.py")] + args, timeout=600)


def _mz_nivel(ruta, ini, dur):
    e = subprocess.run([FFMPEG, "-hide_banner", "-ss", str(ini), "-t", str(dur), "-i", ruta, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.search(r"mean_volume: (-?\d+\.?\d*) dB", e).group(1))


def _mz_md5(ruta):
    return subprocess.run([FFMPEG, "-v", "error", "-i", ruta, "-map", "0:v:0", "-c", "copy", "-f", "md5", "-"], capture_output=True, text=True).stdout.strip()


def t_mezclar_completa():
    tmp = tempfile.mkdtemp(prefix="vea_mz_")
    try:
        r = _mz_material(tmp)
        args = ["--video", r("video.mp4"), "--voz", r("voz.wav"), "--voz-desfase", "0.5", "--musica", r("musica.wav"), "--cues", r("cues.json"),
                "-o", r("salida.mp4"), "--pistas", r("pistas")]
        p = _mz(args)
        if p.returncode:
            return False, (p.stderr or p.stdout)[-200:]
        rep = json.load(open(r("salida.mezcla.json"), encoding="utf-8"))
        srt = open(r("salida.srt"), encoding="utf-8").read()
        lufs, pico = measure_loudness(r("salida.mp4"))
        bajo, hueco = _mz_nivel(r("pistas/musica.wav"), 0.6, 0.7), _mz_nivel(r("pistas/musica.wav"), 2.1, 0.6)
        fin, medio = _mz_nivel(r("pistas/musica.wav"), 5.8, 0.2), _mz_nivel(r("pistas/musica.wav"), 4.5, 0.2)
        ok = (abs(lufs + 16) <= 0.8 and pico <= -1.5 and hueco - bajo >= 4 and medio - fin >= 8
              and _mz_md5(r("video.mp4")) == _mz_md5(r("salida.mp4")) and abs(probe_duration(r("salida.mp4")) - 6) < 0.1
              and "00:00:00,500 --> 00:00:01,500" in srt and "00:00:03,000 --> 00:00:03,800" in srt
              and rep["voz"]["tiempos"] == "voz-words.json" and len(rep["efectos"]) == 2 and rep["voz_sobre_fondo"]["mediana_db"] > 8
              and rep["lufs"] == lufs and not rep["tramos_voz_tapada"])
        return ok, f"{lufs} LUFS, pico {pico}; musica sube {hueco - bajo:.1f} dB en el hueco; SRT +0.5; video intacto"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def t_mezclar_no_sobrescribe():
    tmp = tempfile.mkdtemp(prefix="vea_mz_")
    try:
        r = _mz_material(tmp)
        with open(r("salida.mp4"), "w") as f:
            f.write("original")
        p = _mz(["--video", r("video.mp4"), "--musica", r("musica.wav"), "-o", r("salida.mp4")])
        intacto = open(r("salida.mp4")).read() == "original" and not os.path.exists(r("salida.mezcla.json"))
        d = _mz(["--video", r("video.mp4"), "--voz", r("voz.wav"), "--musica", r("musica.wav"), "-o", r("nueva.mp4"), "--pistas", r("pistas"), "--dry-run"])
        seco = d.returncode == 0 and "PLAN" in d.stdout and all(not os.path.exists(r(n)) for n in ("nueva.mp4", "nueva.mezcla.json", "nueva.srt", "pistas"))
        with open(r("efectos.json"), "w", encoding="utf-8") as f:
            json.dump({"biblioteca": r("no-existe"), "efectos": [{"t": 1.0, "id": "a", "categoria": "pop", "archivo": "pop/fs-467951-ui-button-click.ogg"}]}, f)
        c = _mz(["--video", r("video.mp4"), "--efectos", r("efectos.json"), "--cues", r("cues.json"), "-o", r("fx.mp4"), "--dry-run"])
        manda = c.returncode == 0 and "2.00 s  pop" in c.stdout and "cues sin efecto" in c.stdout
        return p.returncode != 0 and "ya existe" in p.stderr and intacto and seco and manda, "no sobrescribe; --dry-run no escribe; el cue manda sobre efectos.json"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def t_mezclar_salidas_coincidentes():
    tmp = tempfile.mkdtemp(prefix="vea_mz_")
    try:
        r = _mz_material(tmp)
        for informe in (r("salida.mp4"), r("salida.srt")):
            p = _mz(["--video", r("video.mp4"), "--voz", r("voz.wav"), "-o", r("salida.mp4"), "--informe", informe])
            if p.returncode == 0 or "mismo archivo" not in p.stderr or any(os.path.exists(r(n)) for n in ("salida.mp4", "salida.srt")):
                return False, "la colisión no se rechazó antes de escribir"
        return True, "informe coincidente con video o SRT rechazado sin escribir"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def t_mezclar_una_fuente():
    tmp = tempfile.mkdtemp(prefix="vea_mz_")
    try:
        r = _mz_material(tmp)
        hechas = {}
        for nombre, extra in (("voz", ["--voz", r("voz.wav")]), ("musica", ["--musica", r("musica.wav")]), ("efectos", ["--cues", r("cues.json")])):
            p = _mz(["--video", r("video.mp4"), "-o", r(nombre + ".mp4")] + extra)
            if p.returncode:
                return False, f"{nombre}: " + (p.stderr or p.stdout)[-160:]
            hechas[nombre] = measure_loudness(r(nombre + ".mp4"))
        ok = all(abs(hechas[k][0] + 16) <= 0.8 for k in ("voz", "musica")) and all(v[1] <= -1.5 for v in hechas.values())
        return ok, "; ".join(f"{k} {v[0]} LUFS pico {v[1]}" for k, v in hechas.items())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def t_mezclar_avisa_tapada():
    """Musica demasiado fuerte y sin tiempos por palabra: tramos sacados de la energia y aviso con el segundo."""
    tmp = tempfile.mkdtemp(prefix="vea_mz_")
    try:
        r = _mz_material(tmp)
        os.remove(r("voz-words.json"))
        p = _mz(["--video", r("video.mp4"), "--voz", r("voz.wav"), "--musica", r("musica.wav"), "--bajo-voz", "-6", "-o", r("salida.mp4")])
        if p.returncode:
            return False, (p.stderr or p.stdout)[-200:]
        rep = json.load(open(r("salida.mezcla.json"), encoding="utf-8"))
        t = rep["tramos_voz_tapada"]
        ok = rep["voz"]["tiempos"] == "energía de la voz" and len(rep["voz"]["tramos_s"]) == 2 and bool(t) and t[0]["desde_s"] < 1.0 and any("sobresale" in a for a in rep["avisos"])
        return ok, f"{len(t)} tramos tapados, el primero en {t[0]['desde_s'] if t else None} s"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


AUDIO_TESTS = [
    ("voz_local: latino por defecto y Whisper recibe 'es'", t_voz_idioma),
    ("voz_local: --align busca un python que tenga faster-whisper", t_voz_python_whisper),
    ("qa: sin numpy, los scripts se relanzan con el entorno de voz", t_numpy_relanza),
    ("voz: rehacer desde la cache no pisa el tiempo real de generacion", t_voz_computo),
    ("voz: respeta el orden de voces, el genero y las muestras aprobadas", t_voz_orden),
    ("voz: la voz disenada se genera en una sola llamada", t_voz_bloques),
    ("REGRESION voz: las voces Kokoro no se caen al guardar los datos", t_voz_kokoro),
    ("musica revisar: detecta cola muda, pico y falta de duracion", t_musica_revision),
    ("musica recordar: exige la cita del usuario", t_musica_memoria),
    ("mezclar: nivel, pico, musica en huecos, SRT, video", t_mezclar_completa),
    ("mezclar: no sobrescribe y --dry-run no escribe", t_mezclar_no_sobrescribe),
    ("mezclar: rechaza salidas coincidentes antes de escribir", t_mezclar_salidas_coincidentes),
    ("mezclar: funciona con una sola fuente", t_mezclar_una_fuente),
    ("mezclar: avisa con el segundo si la voz queda tapada", t_mezclar_avisa_tapada),
    ("efectos: varia la toma y no sonoriza lo que no toca", t_efectos),
]


# ---------------- remoto.py (sin red: el "equipo remoto" es una carpeta local y un `python -` de verdad)

def _remoto(tmp, **ajustes):
    """Config de prueba + remoto con el transporte cambiado. Devuelve (modulo, correr(args) -> (codigo, texto), restaurar)."""
    remoto = importlib.import_module("remoto")
    cfg = os.path.join(tmp, "config.json")
    ajustes.setdefault("remoto_recibidos", os.path.join(tmp, "recibidos"))
    with open(cfg, "w", encoding="utf-8") as f:
        json.dump(ajustes, f)
    claves = ("GUI_SKILLS_CONFIG", "VEA_REMOTO", "VEA_REMOTO_HOST", "VEA_REMOTO_SSH", "PATH")
    previo = {k: os.environ.get(k) for k in claves}
    for k in claves[1:4]:
        os.environ.pop(k, None)
    os.environ["GUI_SKILLS_CONFIG"] = cfg
    os.environ["PATH"] = os.path.dirname(shutil.which(FFMPEG) or FFMPEG) + os.pathsep + os.environ["PATH"]
    original = remoto.Transporte

    class Carpeta(original):
        def cmd_agente(self, conectar=8):
            return [sys.executable, "-"]

        def subir(self, origenes, destino):
            for o in origenes:
                d = os.path.join(destino, os.path.basename(o))
                shutil.copytree(o, d) if os.path.isdir(o) else shutil.copy2(o, d)

        def bajar(self, origen, destino):
            shutil.copy2(origen, destino)

    remoto.Transporte = Carpeta

    def correr(*args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            codigo = remoto.main(list(args))
        return codigo, buf.getvalue()

    def restaurar():
        remoto.Transporte = original
        for k, v in previo.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        shutil.rmtree(tmp, ignore_errors=True)

    return remoto, correr, restaurar


def t_remoto_sin_equipo():
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    remoto, correr, restaurar = _remoto(tmp)
    try:
        sin = correr("comprobar", "--para", "render")
        lanzar = correr("lanzar", "musica", "--tema", "x", "--motor", "claude", "--pieza", "calida")
        with open(os.environ["GUI_SKILLS_CONFIG"], "w", encoding="utf-8") as f:
            json.dump({"remoto_host": "equipo-prueba", "remoto_trabajos": os.path.join(tmp, "a", "trabajos"), "remoto_activo": False}, f)
        apagado_a_mano = correr("comprobar")
        os.environ["VEA_REMOTO"] = "1"

        def muerto(self, orden, limite=120):
            raise remoto.SinConexion("sin red")

        remoto.Transporte.agente = muerto
        apagado = correr("comprobar", "--para", "voz")
    finally:
        restaurar()
    got = [(sin[0], sin[1].split(":")[0]), (apagado_a_mano[0], apagado_a_mano[1].split(":")[0]), (apagado[0], apagado[1].split(":")[0])]
    ok = got == [(0, "SIN_CONFIG"), (0, "DESACTIVADO"), (0, "APAGADO")] and lanzar[0] == 1
    return ok, f"comprobar: {', '.join(g[1] for g in got)} (todos con codigo 0); lanzar sin equipo -> {lanzar[0]}"


def t_remoto_ida_y_vuelta():
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    trabajos = os.path.join(tmp, "Escritorio con espacios", "trabajos")
    _, correr, restaurar = _remoto(tmp, remoto_host="equipo-prueba", remoto_trabajos=trabajos)
    try:
        entrada = os.path.join(tmp, "mi audio.wav")
        ff(["-f", "lavfi", "-i", "sine=f=220:d=1", entrada])
        ajeno = os.path.join(trabajos, "no-es-un-trabajo")
        os.makedirs(ajeno)
        render = ("lanzar", "render", "--tema", "Prueba Ñandú", "--motor", "ffmpeg", "--entrada", entrada)
        orden = ("--", "-i", "entrada/mi audio.wav", "salida/copia de prueba.wav")
        seco = correr(*render, "--dry-run", *orden)
        seco_limpio = seco[0] == 0 and os.listdir(trabajos) == ["no-es-un-trabajo"]
        falta = correr("comprobar", "--para", "musica")
        lanzado = correr(*render, "--sin-traer", *orden)
        nombre = lanzado[1].split()[1]
        for _ in range(120):
            estado = correr("estado", nombre)
            if " en_cola" not in estado[1] and " corriendo" not in estado[1]:
                break
            time.sleep(0.5)
        destino = os.path.join(tmp, "resultados")
        traido = correr("traer", nombre, "--destino", destino)
        salida = os.path.join(destino, "copia de prueba.wav")
        llego = os.path.getsize(salida) if os.path.exists(salida) else 0
        otra = correr("traer", nombre, "--destino", destino)
        with open(salida, "wb") as f:
            f.write(b"mio")
        choque = correr("traer", nombre, "--destino", destino)
        with open(salida, "rb") as f:
            intacto = f.read() == b"mio"
        sin_bandera = correr("limpiar", nombre)
        sigue = os.path.isdir(os.path.join(trabajos, nombre))
        borrado = correr("limpiar", nombre, "--si-borrar")
        quedan = os.listdir(trabajos)
    finally:
        restaurar()
    pasos = {"dry-run no crea nada": seco_limpio, "dice que motor falta": falta[1].startswith("FALTA") and "ace_step_model" in falta[1],
             "lanza": lanzado[0] == 0 and nombre.endswith("-prueba-nandu"), "termina": ": terminado" in estado[1],
             "trae": traido[0] == 0 and llego > 1000, "repetir no falla": otra[0] == 0 and "ya estaban" in otra[1],
             "no sobrescribe": choque[0] == 1 and intacto, "limpiar pide bandera": sin_bandera[0] == 2 and sigue,
             "limpia solo el suyo": borrado[0] == 0 and quedan == ["no-es-un-trabajo"]}
    mal = [k for k, v in pasos.items() if not v]
    return not mal, ("lanzar, estado, traer y limpiar en una ruta con espacios" if not mal
                     else f"fallan {mal}: comprobar={falta[1][:200]!r} estado={estado[1][-120:]!r} traer={traido[1][-120:]!r}")


def t_remoto_limpiar_seguro():
    eq = importlib.import_module("remoto_equipo")
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    trabajos = os.path.join(tmp, "a", "trabajos")
    fuera = os.path.join(tmp, "fuera")

    def trabajo(ruta, traido):
        os.makedirs(ruta)
        for n in ("trabajo.json", "traido.json")[:2 if traido else 1]:
            with open(os.path.join(ruta, n), "w", encoding="utf-8") as f:
                f.write("{}")

    def rechaza(nombre, raiz=trabajos):
        try:
            eq.atender({"op": "limpiar", "trabajos": raiz, "nombre": nombre, "confirmado": True}, cfg={})
        except eq.Rechazo:
            return True
        return False

    try:
        trabajo(fuera, True)
        trabajo(os.path.join(trabajos, "2026-01-01-sin-traer"), False)
        casos = {"..": rechaza(".."), "salida del arbol": rechaza("2026-01-01-x/../../fuera"), "ruta absoluta": rechaza(fuera),
                 "sin traer": rechaza("2026-01-01-sin-traer"), "raiz de disco": rechaza("2026-01-01-x", os.path.abspath(os.sep))}
        vivo = os.path.join(trabajos, "2026-01-01-corriendo")
        trabajo(vivo, True)
        eq.escribir_json(os.path.join(vivo, "estado.json"), {"estado": "corriendo", "pid": os.getpid(), "marca": eq.marca_de_proceso(os.getpid())})
        casos["en curso"] = rechaza("2026-01-01-corriendo")
        eq.escribir_json(os.path.join(vivo, "estado.json"), {"estado": "corriendo", "pid": os.getpid(), "marca": -1})
        casos["cortado sale interrumpido"] = eq.estado_de(vivo)["estado"] == "interrumpido"
        if os.name == "nt":
            import _winapi
            _winapi.CreateJunction(fuera, os.path.join(trabajos, "2026-01-01-enlace"))
            casos["junction hacia fuera"] = rechaza("2026-01-01-enlace")
        casos["no borro nada ajeno"] = os.path.exists(os.path.join(fuera, "trabajo.json"))
    finally:
        enlace = os.path.join(trabajos, "2026-01-01-enlace")
        if os.path.isdir(enlace):
            os.rmdir(enlace)
        shutil.rmtree(tmp, ignore_errors=True)
    mal = [k for k, v in casos.items() if not v]
    return not mal, "rechaza rutas ajenas, sin traer y en curso; detecta el cortado" if not mal else f"fallan: {mal}"


def t_remoto_entrega():
    """El resultado llega solo: con --esperar y por la espera que deja `lanzar`; nunca pisa lo que ya habia."""
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    trabajos = os.path.join(tmp, "a b", "trabajos")
    remoto, correr, restaurar = _remoto(tmp, remoto_host="equipo-prueba", remoto_trabajos=trabajos)
    original, esperas = remoto.arrancar_espera, []
    try:
        remoto.arrancar_espera = esperas.append
        hoy = time.strftime("%Y-%m-%d")
        orden = ("--", "-f", "lavfi", "-i", "sine=d=1", "salida/tono.wav")
        destino = os.path.join(tmp, "05-entregables", "pieza")
        esperando = correr("lanzar", "render", "--tema", "uno", "--motor", "ffmpeg", "--destino", destino, "--esperar", *orden)
        llego = os.path.join(destino, "tono.wav")
        directo = os.path.isfile(llego) and f"LLEGO: {llego}" in esperando[1] and os.listdir(destino) == ["tono.wav"]
        os.makedirs(os.path.join(tmp, "recibidos", hoy + "-dos"))
        with open(os.path.join(tmp, "recibidos", hoy + "-dos", "tono.wav"), "wb") as f:
            f.write(b"mio")
        solo = correr("lanzar", "render", "--tema", "dos", "--motor", "ffmpeg", *orden)
        remoto.vigilar(remoto.ficha_local(esperas[-1]))
        apartado = os.path.join(tmp, "recibidos", hoy + "-dos-2", "tono.wav")
        with open(os.path.join(tmp, "recibidos", hoy + "-dos", "tono.wav"), "rb") as f:
            intacto = f.read() == b"mio"
        fallo = correr("lanzar", "render", "--tema", "tres", "--motor", "ffmpeg", "--esperar", "--", "-i", "entrada/no.wav", "salida/x.wav")
        sin_carpeta = not os.path.exists(os.path.join(tmp, "recibidos", hoy + "-tres"))
    finally:
        remoto.arrancar_espera = original
        restaurar()
    pasos = {"--esperar trae al destino": esperando[0] == 0 and directo, "lanzar deja la espera": solo[0] == 0 and len(esperas) == 1,
             "la espera trae y aparta": os.path.basename(apartado) == "tono.wav" and intacto, "fallo sin carpeta vacia": fallo[0] == 1 and sin_carpeta}
    mal = [k for k, v in pasos.items() if not v]
    return not mal, "llega solo, sin pisar; el fallido solo deja su registro" if not mal else f"fallan {mal}: {esperando[1][-200:]!r}"


def t_remoto_proyectos():
    rp = importlib.import_module("remoto_proyecto")
    eq = importlib.import_module("remoto_equipo")
    tmp = tempfile.mkdtemp(prefix="vea_rem_")

    def crear(*partes, texto="x"):
        ruta = os.path.join(tmp, *partes)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
        return ruta.replace(os.sep, "/")

    def clip(servicio, **props):
        return "<producer>" + "".join(f'<property name="{k.replace("__", ":")}">{v}</property>'
                                      for k, v in dict(props, mlt_service=servicio).items()) + "</producer>"

    try:
        video, liviano = crear("fuera", "mi clip.mp4"), crear("p", "proxies", "liviano.mp4")
        crear("p", "media", "f_0001.png"), crear("p", "media", "f_0002.png"), crear("p", "cubo.cube")
        partes = [clip("avformat", resource=video), clip("color", resource="#ff000000"), clip("qimage", resource="media/f_%04d.png"),
                  clip("timewarp", resource="2:" + video, warp_resource=video), clip("avformat", **{"av.file": "cubo.cube"}),
                  clip("avformat", resource=liviano, shotcut__proxy="1", shotcut__resource=video)]
        texto = f'<mlt root="{os.path.join(tmp, "p")}"><consumer target="destino-de-este-equipo.mp4"/>{"".join(partes)}</mlt>'
        proyecto = crear("p", "corte.mlt", texto=texto)
        datos, archivos = rp.mlt(proyecto)
        nuevo = datos.decode("utf-8")
        nombres = sorted(os.path.basename(x) for x in archivos.values())
        mlt_ok = (nombres == ["cubo.cube", "f_0001.png", "f_0002.png", "mi clip.mp4"] and tmp.replace(os.sep, "/") not in nuevo
                  and tmp not in nuevo and "<consumer" not in nuevo and "2:media/" in nuevo and "shotcut:proxy" not in nuevo
                  and nuevo.count("#ff000000") == 1 and all(not os.path.isabs(k) for k in archivos))
        with open(proyecto, encoding="utf-8") as f:
            intacto = f.read() == texto

        def falta(fn, ruta):
            try:
                fn(ruta)
            except rp.ProyectoIncompleto as e:
                return "no-esta" in str(e)
            return False

        roto = crear("p", "roto.mlt", texto="<mlt>" + clip("avformat", resource="no-esta.mp4") + "</mlt>")
        item = lambda **kw: {"kind": dict({"type": "Footage"}, **kw)}
        ec = crear("p", "pieza.ecproj", texto=json.dumps({"items": {"1": item(path=video), "2": item(path="media/f_0001.png",
                   sequence=["media/f_0001.png", "media/f_0002.png"])}, "renderQueue": [{"output": video}]}))
        datos, archivos = rp.ecproj(ec)
        p = json.loads(datos)
        rutas = [p["items"]["1"]["kind"]["path"]] + p["items"]["2"]["kind"]["sequence"]
        ec_ok = sorted(rutas) == sorted(archivos) and p["renderQueue"][0]["output"] == video
        ec_roto = crear("p", "roto.ecproj", texto=json.dumps({"items": {"1": item(path="no-esta.png")}}))
        exe = crear("base", "programas", "effectcraft", "effectcraft-9", "effectcraft-cli.exe")
        cfg = eq.con_programas({}, os.path.join(tmp, "base", "trabajos"))
        hallado = os.path.normcase(os.path.normpath(eq.programa(cfg, "effectcraft-cli") or ".")) == os.path.normcase(os.path.normpath(exe))
        hallado = hallado or bool(shutil.which("effectcraft-cli"))
        casos = {"mlt reescrito": mlt_ok, "original intacto": intacto, "mlt con falta": falta(rp.mlt, roto), "ecproj reescrito": ec_ok,
                 "ecproj con falta": falta(rp.ecproj, ec_roto), "encuentra en programas/": hallado}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    mal = [k for k, v in casos.items() if not v]
    return not mal, ".mlt y .ecproj viajan con sus archivos; lo que falta se dice" if not mal else f"fallan: {mal}"


SONDA = """import ctypes, json, os, subprocess, sys
from ctypes import wintypes
class SI(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("r", wintypes.LPWSTR), ("d", wintypes.LPWSTR), ("t", wintypes.LPWSTR)] + [
        (n, wintypes.DWORD) for n in ("x", "y", "xs", "ys", "xc", "yc", "fill", "flags")] + [
        ("show", wintypes.WORD), ("cb2", wintypes.WORD), ("r2", ctypes.c_void_p), ("i", wintypes.HANDLE), ("o", wintypes.HANDLE), ("e", wintypes.HANDLE)]
si = SI()
ctypes.windll.kernel32.GetStartupInfoW(ctypes.byref(si))
ctypes.windll.kernel32.GetConsoleWindow.restype = wintypes.HWND
h = ctypes.windll.kernel32.GetConsoleWindow()
yo = [{"exe": os.path.basename(sys.executable).lower(), "pid": os.getpid(), "oculto": bool(si.flags & 1 and si.show == 0),
       "visible": bool(h and ctypes.windll.user32.IsWindowVisible(wintypes.HWND(h)))}]
nivel = int(sys.argv[1])
if nivel:
    python = os.path.join(os.path.dirname(sys.executable), "python.exe")
    r = subprocess.run([python, __file__, str(nivel - 1)], capture_output=True, text=True,
                       creationflags=subprocess.CREATE_NO_WINDOW if nivel == 2 else 0)
    yo += json.loads(r.stdout)
if nivel == 2:
    with open(sys.argv[2] + ".parte", "w") as f:
        json.dump(yo, f)
    os.replace(sys.argv[2] + ".parte", sys.argv[2])
else:
    print(json.dumps(yo))
"""


def _consolas_visibles():
    import ctypes
    from ctypes import wintypes
    u, halladas = ctypes.windll.user32, set()

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def ver(h, _):
        if u.IsWindowVisible(h):
            clase = ctypes.create_unicode_buffer(64)
            u.GetClassNameW(h, clase, 64)
            if clase.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS"):
                halladas.add(h)
        return True

    u.EnumWindows(ver, 0)
    return halladas


def t_remoto_sin_ventanas():
    import ast
    sin_flags, lanzamientos = [], 0
    for n in ("remoto.py", "remoto_equipo.py", "remoto_proyecto.py", "remoto_args.py"):
        with open(os.path.join(HERE, n), encoding="utf-8") as f:
            arbol = ast.parse(f.read())
        for x in ast.walk(arbol):
            if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and getattr(x.func.value, "id", "") in ("subprocess", "os") \
                    and x.func.attr in ("run", "Popen", "call", "check_call", "check_output", "system", "popen", "startfile"):
                claves = {k.arg for k in x.keywords}
                lanzamientos += 1
                if not claves & {"creationflags", "start_new_session"}:          # start_new_session: rama que no es Windows
                    sin_flags.append(f"{n}:{x.lineno}")
    if os.name != "nt":
        return not sin_flags, f"{lanzamientos} lanzamientos revisados"
    eq = importlib.import_module("remoto_equipo")
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    base = getattr(sys, "_base_executable", sys.executable)
    ocultos, niveles, nuevas = False, [], set()
    try:
        sonda = os.path.join(tmp, "sonda.py")
        with open(sonda, "w", encoding="utf-8") as f:
            f.write(SONDA)
        antes = _consolas_visibles()
        # el lanzador de un entorno virtual no hereda ShowWindow: eso se mira con el Python base; las consolas, con los dos
        for n, python in enumerate(dict.fromkeys((base, sys.executable))):
            salida = os.path.join(tmp, f"salida{n}.json")
            eq.arrancar_desligado([python, sonda, "2", salida], tmp)          # como arranca un trabajo: WMI
            fin = time.time() + 60
            while time.time() < fin and not os.path.exists(salida):
                nuevas |= _consolas_visibles() - antes
                time.sleep(0.02)
            with open(salida, encoding="utf-8") as f:
                cadena = json.load(f)
            ocultos = ocultos or cadena[0]["oculto"]
            niveles += cadena
    finally:
        time.sleep(0.5)
        shutil.rmtree(tmp, ignore_errors=True)
    casos = {"todo lanzamiento lleva su bandera": not sin_flags, "WMI con pythonw": niveles[0]["exe"] == "pythonw.exe",
             "WMI con ventana oculta": ocultos, "ni el ni sus hijos muestran consola": not any(x["visible"] for x in niveles),
             "no aparecio ninguna ventana": not nuevas}
    mal = [k for k, v in casos.items() if not v]
    return not mal, (f"{lanzamientos} lanzamientos con bandera; proceso por WMI, hijo y nieto sin ventana" if not mal
                     else f"fallan {mal}: {sin_flags} {niveles}")


def _enlazar(destino, enlace):
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(destino, enlace)
    else:
        os.symlink(destino, enlace)


def t_remoto_argumentos():
    ra = importlib.import_module("remoto_args")
    malos = {
        "ffmpeg": [["-i", "entrada/a.mp4", "C:/x.mp4"], ["C:salida.mp4"], [r"\\equipo\x\a.mp4"], ["/tmp/x.mp4"], ["../x.mp4"],  # privacy-scan: ignore (ruta inventada)
                   ["salida/../../x.mp4"], [r"..\x.mp4"], ["-vf", r"metadata=print:file=C\\:/x.txt"], ["-vf", "metadata=print:file=../../x.txt"],
                   ["-vf", "ssim=f=/x.log"], ["-passlogfile", "D:\\x"], ["-f", "tee", "salida/a.mp4|[f=mp4]../b.mp4"], ["rtmp://x/y"],
                   ["-progress", "file:C:/x"], ["-dump_attachment:t", ""], ["-filter_complex_script", "entrada/f.txt"],
                   ["-/filter_complex", "entrada/f.txt"]],
        "mezclar": [["-o", "C:/x.mp4"], ["-oC:\\x.mp4"], ["--informe=..\\x.json"], ["--pistas", "/tmp"]],  # privacy-scan: ignore (ruta inventada)
        "shotcut": [["target=otro.mp4"], ["-consumer", "avformat:x.mp4"], ["x264-params=stats=C:/x"], ["otro.mp4"], ["-serialize"]],
        "effectcraft": [["--out", "x.mp4"], ["--queue"], ["--project=x.ecproj"], ["--template", "a"], ["suelto.mp4"]],
        "hyperframes": [["init", "x"], ["upgrade"], ["render", "-o", "salida/a&calc.mp4"], ["render", "%TEMP%"],
                        ["render", "-o", "..\\x.mp4"], ["render", "-oC:/x.mp4"], ["render", "entrada/a^b"], ["render", "a|b"],
                        ["render", "--batch", "entrada/filas.json", "-o", "salida/{nombre}.mp4"]],
    }
    buenos = {
        "ffmpeg": [["-i", "entrada/mi audio.wav", "salida/copia de prueba.wav"], ["-f", "lavfi", "-i", "sine=d=1", "salida/tono.wav"],
                   ["-i", "entrada/a.mp4", "-map", "0:v", "-map", "0:a?", "-vf",
                    "scale=1280:-2,fps=30000/1001,drawtext=text='24/7':x=(w-tw)/2:fontfile=entrada/f.ttf", "-filter_complex",
                    "[0:v]scale=iw/2:ih*9/16[v];[v]null", "-ss", "00:00:01.5", "-c:v", "libx264", "salida/Q&A 100%...mp4"]],
        "mezclar": [["--video", "entrada/imagen.mp4", "--voz", "entrada/voz.wav", "--voz-desfase", "0.35", "-o", "salida/pieza.mp4"]],
        "shotcut": [["crf=20", "s=1280x720", "x264-params=keyint=30:scenecut=0"], []],
        "effectcraft": [["--start", "1", "--fps", "30", "--quality=draft", "--allow-missing"], []],
        "hyperframes": [["render", "entrada/pieza", "-o", "salida/hf.mp4", "--fps", "30", "--workers", "2"],
                        ["render", "entrada/pieza", "--batch", "entrada/filas.json", "-o", "salida/v-{index}.mp4"]],
    }
    pasan = [(m, a) for m, casos in malos.items() for a in casos if ra.revisar(m, a) is None]
    frenados = [(m, a, ra.revisar(m, a)) for m, casos in buenos.items() for a in casos if ra.revisar(m, a)]

    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    trabajos = os.path.join(tmp, "a", "trabajos")
    _, correr, restaurar = _remoto(tmp, remoto_host="equipo-prueba", remoto_trabajos=trabajos)
    try:
        orden = ("lanzar", "render", "--tema", "x", "--motor", "ffmpeg")
        fin = ("--", "-f", "lavfi", "-i", "sine=d=1", "../../fuera.wav")
        envio, seco = correr(*orden, "--sin-traer", *fin), correr(*orden, "--dry-run", *fin)
        antes = envio[0] == 1 and seco[0] == 1 and "no se envia" in envio[1] and "entrada/" in envio[1] and not os.path.exists(trabajos)
    finally:
        restaurar()
    ok = not pasan and not frenados and antes
    total = sum(len(v) for v in malos.values())
    return ok, f"{total} formas de escapar rechazadas antes de enviar; lo legitimo pasa" if ok else f"pasan {pasan}; frenados {frenados}; antes={antes}"


def t_remoto_cmd():
    """Un .cmd nunca recibe algo que cmd.exe tome como orden."""
    eq = importlib.import_module("remoto_equipo")
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    previo = {k: os.environ.get(k) for k in ("GUI_SKILLS_CONFIG", "PATH")}
    try:
        motor = os.path.join(tmp, "motor falso.cmd")
        with open(motor, "w", encoding="ascii") as f:
            f.write("@echo off\n>visto.txt echo %*\n")
        os.environ["GUI_SKILLS_CONFIG"] = os.path.join(tmp, "config.json")
        with open(os.environ["GUI_SKILLS_CONFIG"], "w", encoding="utf-8") as f:
            json.dump({"hyperframes": motor}, f)

        def probar(n, argumento):
            ruta = os.path.join(tmp, "trabajos", f"2026-01-01-{n}")
            os.makedirs(ruta)
            eq.escribir_json(os.path.join(ruta, "trabajo.json"), {"comando": ["{programa:hyperframes}", "render", argumento]})
            eq.correr(ruta)
            return ruta, eq.leer_json(os.path.join(ruta, "estado.json"))["estado"]

        frenados = []
        for n, malo in enumerate(("a&echo.>marca.txt", "a|more", "%PATH%", 'a" & echo.>marca.txt & "', "a^b", "!x!", "a\nb")):
            ruta, estado = probar(n, malo)
            frenados.append(estado == "fallo" and not os.path.exists(os.path.join(ruta, "marca.txt"))
                            and not os.path.exists(os.path.join(ruta, "visto.txt")))
        normal = curvas = True
        if os.name == "nt":
            ruta, estado = probar(99, "salida/con espacios (v2).mp4")
            normal = estado == "terminado" and os.path.exists(os.path.join(ruta, "visto.txt"))
            raro = os.path.join(tmp, "l\u2019a\u2018b'c")          # comillas que PowerShell tambien toma como cierre
            os.makedirs(raro)
            eq.arrancar_desligado([sys.executable, "-c", "open('ok', 'w').close()"], raro)
            limite = time.time() + 60
            while time.time() < limite and not os.path.exists(os.path.join(raro, "ok")):
                time.sleep(0.2)
            curvas = os.path.exists(os.path.join(raro, "ok"))
    finally:
        for k, v in previo.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        time.sleep(0.5)
        shutil.rmtree(tmp, ignore_errors=True)
    ok = all(frenados) and normal and curvas
    return ok, (f"{len(frenados)} ordenes escondidas sin ejecutar; el nombre normal corre" if ok
                else f"frenados={frenados} normal={normal} comillas={curvas}")


def t_remoto_enlaces():
    """Ni limpiar, ni las salidas, ni lo que llega siguen un enlace fuera de su carpeta."""
    eq = importlib.import_module("remoto_equipo")
    remoto = importlib.import_module("remoto")
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    trabajos, fuera = os.path.join(tmp, "a", "trabajos"), os.path.join(tmp, "fuera")
    mio = os.path.join(fuera, "sub", "mio.txt")
    original = remoto.Transporte
    enlaces = []

    def enlazar(destino, enlace):
        _enlazar(destino, enlace)
        enlaces.append(enlace)

    def rechaza(fn, *args, con=eq.Rechazo):
        try:
            fn(*args)
        except con:
            return True
        return False

    try:
        os.makedirs(os.path.dirname(mio))
        with open(mio, "wb") as f:
            f.write(b"x" * 500000)
        ruta = os.path.join(trabajos, "2026-01-01-con-enlaces")
        for d in ("salida", os.path.join("entrada", "hondo")):
            os.makedirs(os.path.join(ruta, d))
        for n in ("trabajo.json", "traido.json"):
            eq.escribir_json(os.path.join(ruta, n), {})
        enlazar(fuera, os.path.join(ruta, "entrada", "hondo", "enlace"))
        enlazar(fuera, os.path.join(ruta, "salida", "enlace"))
        casos = {"salida con enlace dentro": rechaza(eq.resultados, ruta)}
        otro = os.path.join(trabajos, "2026-01-01-salida-es-enlace")
        os.makedirs(otro)
        enlazar(fuera, os.path.join(otro, "salida"))
        casos["salida que es enlace"] = rechaza(eq.resultados, otro)
        orden = {"op": "limpiar", "trabajos": trabajos, "nombre": os.path.basename(ruta)}
        casos["no cuenta lo de fuera"] = eq.atender(orden, cfg={})["bytes"] < 1000
        eq.atender(dict(orden, confirmado=True), cfg={})
        casos["limpiar borra el trabajo"] = not os.path.exists(ruta)
        eq.borrar_arbol(otro)
        casos["lo de fuera intacto"] = os.path.isfile(mio) and os.path.getsize(mio) == 500000

        class Falso:
            def __init__(self, c):
                pass

            def agente(self, orden, *a):
                return {"estado": "terminado", "ruta": "x", "archivos": [{"rel": "salida/sub/nuevo.txt", "bytes": 1, "sha256": "0"}]}

            def bajar(self, origen, destino):
                with open(destino, "wb") as f:
                    f.write(b"y")

        remoto.Transporte = Falso
        destino = os.path.join(tmp, "destino")
        os.makedirs(destino)
        enlazar(os.path.join(fuera, "sub"), os.path.join(destino, "sub"))
        casos["no escribe por un enlace del destino"] = rechaza(remoto.recibir, {"trabajos": "x", "recibidos": tmp}, "2026-01-01-x",
                                                                 destino, con=remoto.Fallo) and os.listdir(os.path.dirname(mio)) == ["mio.txt"]
    finally:
        remoto.Transporte = original
        for e in enlaces:
            if eq.es_enlace(e):
                eq.borrar_arbol(e, ignorar=True)
        eq.borrar_arbol(tmp, ignorar=True)
    mal = [k for k, v in casos.items() if not v]
    return not mal, "enlaces quitados sin seguirlos; lo de fuera intacto" if not mal else f"fallan: {mal}"


def t_remoto_vigilante():
    """La espera siempre termina sola y no se duplica."""
    eq = importlib.import_module("remoto_equipo")
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    remoto, correr, restaurar = _remoto(tmp, remoto_host="equipo-prueba", remoto_trabajos=os.path.join(tmp, "a", "trabajos"))
    topes = ("PAUSA_S", "PAUSA_MAX_S", "ESPERA_MAX_S", "SIN_CONEXION_MAX_S")
    previos = {k: getattr(remoto, k) for k in topes}
    original = remoto.Transporte.agente
    nombre, llamadas, casos = "2026-01-01-x", [], {}
    c = remoto.ajustes()
    ficha = remoto.ficha_local(nombre)

    def con(responde, **limites):
        """Corre la espera con un equipo simulado. Devuelve (codigo o el Fallo en texto, preguntas hechas)."""
        for k in topes:
            setattr(remoto, k, limites.get(k, 0.01 if k.startswith("PAUSA") else 60))
        llamadas.clear()

        def agente(self, orden, limite=120):
            llamadas.append(orden["op"])
            if len(llamadas) > 50:
                raise AssertionError("la espera no termina")
            return responde(orden)

        remoto.Transporte.agente = agente
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                return remoto.esperar(c, nombre), len(llamadas)
            except remoto.Fallo as e:
                return str(e), len(llamadas)

    def lanza(error):
        def responde(orden):
            raise error
        return responde

    corriendo = lambda orden: {"estado": "corriendo"}
    try:
        os.makedirs(remoto.carpeta_local(), exist_ok=True)
        eq.escribir_json(ficha, {"destino": tmp, "lanzado": 100.0})
        r = con(lanza(remoto.Fallo(eq.NO_EXISTE + nombre)))
        casos["trabajo borrado alla"] = r[1] == 1 and eq.NO_EXISTE in r[0]
        r = con(lanza(remoto.Fallo("otra cosa")))
        casos["fallo repetido"] = r == ("otra cosa", 5)
        r = con(lanza(remoto.SinConexion("apagado")), SIN_CONEXION_MAX_S=0)
        casos["demasiado sin conexion"] = r[1] == 1 and "sin conexion" in r[0]

        def se_cae_al_traer(orden):
            if orden["op"] == "estado":
                return {"estado": "terminado"}
            raise remoto.SinConexion("se cae al traer")

        r = con(se_cae_al_traer, SIN_CONEXION_MAX_S=0.05)
        casos["se cae siempre al traer"] = isinstance(r[0], str) and "sin conexion" in r[0]
        r = con(corriendo, ESPERA_MAX_S=0)
        casos["tope total"] = r[1] == 1 and "sin terminar" in r[0]

        def se_olvida(orden):
            os.remove(ficha)
            return {"estado": "corriendo"}

        casos["olvidado aqui"] = con(se_olvida) == (1, 1)
        eq.escribir_json(ficha, {"destino": tmp, "lanzado": 100.0})
        with remoto.cerrojo(f"{nombre}.100000") as libre:
            casos["no se duplica"] = libre and con(corriendo) == (1, 0)
            otro = subprocess.run([sys.executable, os.path.join(HERE, "remoto.py"), "vigilar", ficha], capture_output=True,
                                  stdin=subprocess.DEVNULL, timeout=60, creationflags=eq.SIN_VENTANA)
            with open(os.path.splitext(ficha)[0] + ".log", encoding="utf-8") as f:
                casos["ni desde otro proceso"] = otro.returncode == 1 and "ya hay otra espera" in f.read()
        casos["candado limpio"] = not [n for n in os.listdir(remoto.carpeta_local()) if n.endswith(".cerrojo")]
        remoto.Transporte.agente = lambda self, orden, limite=120: {"borrado": True, "ruta": "x", "bytes": 0}
        casos["limpiar detiene la espera"] = correr("limpiar", nombre, "--si-borrar")[0] == 0 and not os.path.exists(ficha)
    finally:
        remoto.Transporte.agente = original
        for k, v in previos.items():
            setattr(remoto, k, v)
        restaurar()
    mal = [k for k, v in casos.items() if not v]
    return not mal, "termina por tope, borrado o fallo repetido; una sola por trabajo" if not mal else f"fallan: {mal}"


def t_remoto_alerta():
    """REGRESION: voz generada + aviso de Whisper no es un fallo: llega con su ALERTA. Y HyperFrames no se cancela."""
    eq = importlib.import_module("remoto_equipo")
    voz = importlib.import_module("voz")
    tmp = tempfile.mkdtemp(prefix="vea_rem_")
    trabajos = os.path.join(tmp, "a", "trabajos")
    remoto, correr, restaurar = _remoto(tmp, remoto_host="equipo-prueba", remoto_trabajos=trabajos)
    casos, alinear = {}, voz.voz_local.alinear
    try:
        guion = os.path.join(tmp, "guion.txt")
        with open(guion, "w", encoding="utf-8") as f:
            f.write("hola mundo")

        def cotejar(oido):
            def falso(_guion, wav, out, _lang):
                with open(os.path.join(out, "voz-words.json"), "w", encoding="utf-8") as f:
                    json.dump({os.path.basename(wav): [{"w": x} for x in oido.split()]}, f)
                return 0
            voz.voz_local.alinear = falso
            with contextlib.redirect_stdout(io.StringIO()):
                return voz.revisar_transcripcion(guion, os.path.join(tmp, "voz.wav"), tmp, "es")

        aviso = os.path.join(tmp, voz.ARCHIVO_ALERTA)
        casos["sin diferencias: 0 y sin aviso"] = cotejar("hola mundo") == 0 and not os.path.exists(aviso)
        casos["con diferencias: codigo propio y aviso escrito"] = cotejar("hola mundo fetek") == voz.ALERTA_GUION and "fetek" in open(aviso, encoding="utf-8").read()
        ficha_voz = remoto.preparar(remoto.build_parser().parse_args(["lanzar", "voz", guion, "--tema", "x", "--voz", "ryan"]))["ficha"]
        casos["lanzar voz declara la alerta"] = ficha_voz["alerta"]["codigo"] == voz.ALERTA_GUION

        def trabajo(nombre, codigo, archivos):
            ruta = os.path.join(trabajos, nombre)
            os.makedirs(os.path.join(ruta, "salida"))
            programa = "import os,sys\n" + "".join("open('salida/%s','w').write('x')\n" % x for x in archivos)
            programa += "open('salida/entorno.txt','w').write(os.environ.get('HYPERFRAMES_RENDER_DETACHED','no'))\nsys.exit(%d)" % codigo
            eq.escribir_json(os.path.join(ruta, "trabajo.json"), dict(ficha_voz, tipo="voz", comando=[sys.executable, "-c", programa]))
            eq.correr(ruta)
            destino = os.path.join(tmp, "entrega", nombre)
            return eq.estado_de(ruta), correr("traer", nombre, "--destino", destino), destino

        e, traido, destino = trabajo("2026-01-01-alerta", voz.ALERTA_GUION, ["voz.wav", voz.ARCHIVO_ALERTA])
        casos["queda en alerta, no en fallo"] = e["estado"] == "alerta" and eq.estado_de(os.path.join(trabajos, "2026-01-01-alerta"))["traido"]
        casos["llega la voz con su aviso"] = os.path.isfile(os.path.join(destino, "voz.wav")) and os.path.isfile(os.path.join(destino, voz.ARCHIVO_ALERTA))
        casos["la alerta se ve"] = traido[0] == voz.ALERTA_GUION and "ALERTA 2026-01-01-alerta" in traido[1] and "LLEGO:" in traido[1] and "FALLO" not in traido[1]
        ver = correr("estado", "2026-01-01-alerta")
        casos["estado tambien la muestra"] = ver[0] == voz.ALERTA_GUION and "ALERTA" in ver[1]
        with open(os.path.join(destino, "entorno.txt"), encoding="utf-8") as f:
            casos["el motor recibe HYPERFRAMES_RENDER_DETACHED=1"] = f.read() == "1"
        e, traido, destino = trabajo("2026-01-01-sin-voz", voz.ALERTA_GUION, [voz.ARCHIVO_ALERTA])
        casos["sin voz.wav sigue siendo fallo"] = e["estado"] == "fallo" and traido[0] == 1 and not os.path.exists(destino)
        e, traido, destino = trabajo("2026-01-01-roto", 1, ["voz.wav", voz.ARCHIVO_ALERTA])
        casos["otro codigo sigue siendo fallo"] = e["estado"] == "fallo" and traido[0] == 1
    finally:
        voz.voz_local.alinear = alinear
        restaurar()
    mal = [k for k, v in casos.items() if not v]
    return not mal, "la voz con alerta llega y el aviso se ve; los fallos siguen siendo fallos" if not mal else f"fallan: {mal}"


REMOTO_TESTS = [
    ("remoto: sin equipo, desactivado o apagado -> se hace local", t_remoto_sin_equipo),
    ("remoto: ida y vuelta en ruta con espacios, sin sobrescribir", t_remoto_ida_y_vuelta),
    ("remoto limpiar: solo trabajos traidos y dentro de su carpeta", t_remoto_limpiar_seguro),
    ("remoto: el resultado llega solo y sin sobrescribir", t_remoto_entrega),
    ("remoto: proyectos de Shotcut y EffectCraft viajan completos", t_remoto_proyectos),
    ("remoto: ningun proceso muestra ventana", t_remoto_sin_ventanas),
    ("remoto: los argumentos no salen de la carpeta del trabajo", t_remoto_argumentos),
    ("remoto: un nombre nunca se ejecuta como orden", t_remoto_cmd),
    ("remoto: los enlaces no se siguen", t_remoto_enlaces),
    ("remoto: la espera termina sola y no se duplica", t_remoto_vigilante),
    ("REGRESION remoto: voz con alerta se entrega; HyperFrames sobrevive al padre", t_remoto_alerta),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--speech", action="store_true"); ap.add_argument("--whisper", action="store_true")
    ap.add_argument("--network", action="store_true"); ap.add_argument("--hyperframes", action="store_true")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--voz", action="store_true", help="prueba la voz local (Kokoro, ~30 s; requiere la instalacion de references/narracion-y-demos.md)")
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="vea_selftest_")
    print(f"Selftest video-editing-ai-agent  |  carpeta temporal: {tmp}\n")

    # ---------------- entorno
    check("ffmpeg y ffprobe encontrados", lambda: (os.path.exists(FFMPEG) or bool(shutil.which(FFMPEG))) and (True, FFMPEG))
    check("modulos: numpy, PIL", lambda: (__import__("numpy") and __import__("PIL") and (True, "numpy+PIL")))
    check("faster-whisper (voz, VAD)", lambda: (bool(__import__("importlib.util").util.find_spec("faster_whisper")), "faster_whisper"))
    base, gap, short, built = build_media(tmp)
    if not check("video sintetico creado con ffmpeg", lambda: (built, "base.mp4 6 s con cortes en 2.0 y 4.0")):
        print("\nNo se pudo crear el video de prueba; se aborta."); sys.exit(1)

    # ---------------- mapa de comprension
    out = os.path.join(tmp, "map")
    r = run([os.path.join(HERE, "video_understand.py"), base, "-o", out, "--no-transcribe", "--budget", "8"])
    data = {}
    if os.path.exists(os.path.join(out, "video-map.json")):
        data = json.load(open(os.path.join(out, "video-map.json"), encoding="utf-8"))
    check("video_understand: genera mapa, hojas y fotogramas", lambda: (r.returncode == 0 and bool(data.get("sheets")) and bool(data.get("keyframes")),
                                                                        f"{len(data.get('shots', []))} planos, {len(data.get('keyframes', []))} fotogramas"))
    check("video_understand: detecta 3 planos y cortes en 2.0 y 4.0", lambda: (
        len(data.get("shots", [])) == 3 and all(abs(s - e) < 0.15 for s, e in zip([x["start"] for x in data["shots"][1:]], [2.0, 4.0])),
        "cortes en " + ", ".join(str(x["start"]) for x in data.get("shots", [])[1:])))
    out2 = os.path.join(tmp, "map_short")
    r2 = run([os.path.join(HERE, "video_understand.py"), short, "-o", out2, "--no-transcribe", "--budget", "6"])
    d2 = json.load(open(os.path.join(out2, "video-map.json"), encoding="utf-8")) if os.path.exists(os.path.join(out2, "video-map.json")) else {}
    check("REGRESION: avisa si el audio es mas corto que el video", lambda: (any("MAS CORTO" in g for g in d2.get("gaps", [])), "aviso presente" if any("MAS CORTO" in g for g in d2.get("gaps", [])) else "sin aviso"))

    # ---------------- sondas
    p1 = os.path.join(tmp, "burst.png"); p2 = os.path.join(tmp, "diff.png"); p3 = os.path.join(tmp, "crop.png")
    rb = run([os.path.join(HERE, "frame_probe.py"), base, "--from", "1.8", "--to", "2.2", "--n", "4", "-o", p1])
    rd = run([os.path.join(HERE, "frame_probe.py"), base, "--at", "2.1", "--diff", "0.3", "-o", p2])
    rc = run([os.path.join(HERE, "frame_probe.py"), base, "--at", "1.0", "--crop", "0.1,0.1,0.5,0.5", "--scale", "2", "-o", p3])
    check("frame_probe: rafaga, --diff y --crop", lambda: (all(os.path.exists(p) and os.path.getsize(p) > 500 for p in (p1, p2, p3)) and rb.returncode == rd.returncode == rc.returncode == 0, "3 PNG"))

    # ---------------- cut_dip
    def dip(path, cut):
        r = run([os.path.join(HERE, "cut_dip.py"), path, "--cuts", str(cut), "--json", os.path.join(tmp, "dip.json")])
        return json.load(open(os.path.join(tmp, "dip.json"), encoding="utf-8"))[0]
    d_direct, d_gap = dip(base, 2.0), dip(gap, 2.15)
    check("cut_dip: corte directo = hueco 0 %", lambda: (d_direct.get("gap_max_pct", 99) < 2, f"hueco {d_direct.get('gap_max_pct')} %"))
    check("cut_dip: corte con negro intermedio = hueco alto", lambda: (d_gap.get("gap_max_pct", 0) > 50, f"hueco {d_gap.get('gap_max_pct')} %"))

    # ---------------- VAD
    def vad_sine():
        j = os.path.join(tmp, "vad.json")
        r = run([os.path.join(HERE, "vad_segments.py"), base, "-o", j])
        v = json.load(open(j, encoding="utf-8")) if os.path.exists(j) else {}
        return r.returncode == 0 and v.get("speech_ratio", 1) < 0.3, f"speech_ratio {v.get('speech_ratio')} (un seno NO es voz)"
    check("vad_segments: un tono puro no cuenta como voz", vad_sine)

    # ---------------- fetch_reference (sin red) y regresiones
    fr = importlib.import_module("fetch_reference")
    skill_inside = os.path.join(fr.SKILL_DIR, "referencias_x")
    r_in = run([os.path.join(HERE, "fetch_reference.py"), "info", "https://example.com/x", "-o", skill_inside])
    check("fetch_reference: se niega a escribir dentro de la skill", lambda: (r_in.returncode != 0 and "no se escribe" in (r_in.stdout + r_in.stderr), "rechazado"))
    r_url = run([os.path.join(HERE, "fetch_reference.py"), "info", "ftp://x", "-o", os.path.join(tmp, "ref")])
    check("fetch_reference: rechaza URL que no sea http(s)", lambda: (r_url.returncode != 0 and "http" in (r_url.stdout + r_url.stderr), "rechazada"))
    other = "C:\\" if os.path.splitdrive(fr.SKILL_DIR)[0].upper() != "C:" else "D:\\"
    check("REGRESION: inside() no falla entre discos distintos", lambda: (fr.inside(os.path.join(other, "tmp", "x"), fr.SKILL_DIR) is False, f"{other} vs {fr.SKILL_DIR[:2]}"))
    orig = fr.run
    fr.run = lambda cmd: (101, "{}", "")
    try:
        class A:  # args minimos
            cookies_from_browser = None; cookies_always = False
        code, _, _, _ = fr.attempt(A(), lambda c: ["x"])
    finally:
        fr.run = orig
    check("REGRESION: codigo 101 de yt-dlp cuenta como exito", lambda: (code == 0, f"codigo {code}"))
    check("yt-dlp instalado", lambda: ((lambda rr: (rr.returncode == 0, "version " + rr.stdout.strip().splitlines()[-1]) if rr.returncode == 0 else (False, "no instalado: pip install \"yt-dlp[default]\""))(run(["-m", "yt_dlp", "--version"]))))

    # ---------------- subtitulos para HyperFrames (agrupacion, sin render)
    def captions_rules():
        import random
        rnd = random.Random(7)
        words, t = [], 0.4
        for i in range(120):
            d = rnd.uniform(0.18, 0.5)
            w = "palabra%d" % i + ("." if i % 9 == 8 else "," if i % 5 == 4 else "")
            words.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)})
            t += d + (rnd.choice([0.02, 0.05, 0.1, 0.5]) if i % 7 else 0.02)
        hc = importlib.import_module("hf_captions")
        g = hc.group_words(words, fps=30)
        sizes = [len(x["words"]) for x in g]
        covered = sum(sizes) == len(words)
        order_ok = all(b["start"] >= a["end"] for a, b in zip(g, g[1:]))
        dur_ok = all(x["end"] - x["start"] >= 0.5 - 1e-6 for x in g[:-1])
        size_ok = all(2 <= n <= 5 for n in sizes[:-1])
        return covered and order_ok and dur_ok and size_ok, f"{len(g)} rotulos, {min(sizes)}-{max(sizes)} palabras, sin solapes={order_ok}, >=0.5 s={dur_ok}"
    check("hf_captions: 2-5 palabras, >=0.5 s, sin solapes, todo cubierto", captions_rules)

    # ---------------- video-aprender: pantalla/pizarra, biblioteca de aprendizajes y llamada unica (sin Whisper)
    def build_board():
        from PIL import Image, ImageDraw, ImageFont
        try:
            f1 = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 54); f2 = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 40)
        except Exception:
            f1 = f2 = ImageFont.load_default()
        eq = ["PV = FV / (1 + r)^n", "FV = PV * (1 + r)^n", "n = ln(FV/PV) / ln(1 + r)"]

        def slide(name, title, lines, bg):
            im = Image.new("RGB", (1920, 1080), bg)
            d = ImageDraw.Draw(im)
            d.text((100, 80), title, fill=(20, 20, 60), font=f1)
            for i, l in enumerate(lines):
                d.text((120, 260 + i * 110), l, fill=(30, 30, 30), font=f2)
            pth = os.path.join(tmp, name); im.save(pth); return pth
        seq = [(slide("b1.png", "Valor del dinero", ["Hoy vale mas que manana"], (250, 250, 245)), 3)]
        seq += [(slide(f"bw{k}.png", "Formulas", eq[:k], (255, 255, 255)), 3) for k in (1, 2, 3)]
        seq += [(slide("b5.png", "Resumen", ["Tasa r", "Periodos n"], (240, 248, 255)), 3)]
        args = ["-y"]
        for pth, d in seq:
            args += ["-loop", "1", "-t", str(d), "-framerate", "10", "-i", pth]
        n = len(seq)
        args += ["-filter_complex", "".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1:a=0,format=yuv420p[v]", "-map", "[v]", "-c:v", "libx264", os.path.join(tmp, "pizarra.mp4")]
        ff(args)
        ff(["-loop", "1", "-t", "20", "-framerate", "10", "-i", os.path.join(tmp, "bw3.png"), "-c:v", "libx264", "-crf", "38", "-pix_fmt", "yuv420p", os.path.join(tmp, "estatica.mp4")])
        return os.path.exists(os.path.join(tmp, "pizarra.mp4")) and os.path.exists(os.path.join(tmp, "estatica.mp4"))
    board_ok = build_board()

    def slides_ok():
        out = os.path.join(tmp, "slides_out")
        r = run([os.path.join(HERE, "slides_extract.py"), os.path.join(tmp, "pizarra.mp4"), "-o", out], timeout=120)
        d = json.load(open(os.path.join(out, "slides.json"), encoding="utf-8"))["slides"]
        ts = [x["t"] for x in d]
        want = [0.0, 3.5, 6.5, 9.5, 12.5]
        ok = r.returncode == 0 and len(ts) == 5 and all(abs(a - b) <= 1.0 for a, b in zip(ts, want))
        return ok, f"{len(ts)} estados en {ts} (esperado ~{want})"
    check("slides_extract: detecta una linea nueva de ecuacion y cada diapositiva", slides_ok if board_ok else (lambda: (False, "no se pudo crear el video de pizarra")))

    def static_ok():
        out = os.path.join(tmp, "static_out")
        run([os.path.join(HERE, "slides_extract.py"), os.path.join(tmp, "estatica.mp4"), "-o", out], timeout=120)
        n = len(json.load(open(os.path.join(out, "slides.json"), encoding="utf-8"))["slides"])
        return n == 1, f"{n} estado(s) en una diapositiva estatica muy comprimida (esperado 1: sin ruido de compresion)"
    check("slides_extract: sin falsos positivos por ruido de compresion", static_ok if board_ok else (lambda: (False, "sin video")))

    def learnings_rules():
        env = dict(os.environ, VEA_MEMORY_DIR=os.path.join(tmp, "memoria"))
        sl = os.path.join(HERE, "save_learning.py")
        for i, src in enumerate(["https://youtu.be/AAAAAAAAAAA", "https://youtu.be/BBBBBBBBBBB", "C:/x/c.mp4"]):
            run([sl, "add", "--source", src, "--when", "gancho", "--do", "cortar cada 2 s", "--evidence", f"#0{i} 00:0{i}; 2.{i} s/plano"], env=env)
        no_quote = run([sl, "promote", "A001", "--by", "usuario"], env=env).returncode != 0
        two = run([sl, "promote", "A001", "--by", "repeticion", "--with", "A002", "--why", "mismo patron de corte"], env=env).returncode != 0
        three = run([sl, "promote", "A001", "--by", "repeticion", "--with", "A002,A003", "--why", "mismo patron de corte"], env=env).returncode == 0
        return no_quote and two and three, f"sin cita rechaza={no_quote}, 2 fuentes rechaza={two}, 3 fuentes distintas aprueba={three}"
    check("save_learning: un candidato solo se promueve con cita o 3 fuentes", learnings_rules)

    def aprender_call():
        out = os.path.join(tmp, "aprender_out")
        r = run([os.path.join(HERE, "video_aprender.py"), os.path.join(tmp, "pizarra.mp4"), "--modo", "contenido", "--no-transcribe", "--goal", "prueba", "-o", out], timeout=180)
        ok = r.returncode == 0 and all(os.path.exists(os.path.join(out, f)) for f in ("contenido.md", "analisis.md", os.path.join("pantalla", "slides.json")))
        return ok, "contenido.md + analisis.md + pantalla/ creados" if ok else (r.stderr or r.stdout)[-150:]
    check("video_aprender: una llamada genera contenido.md, analisis.md y pantalla/", aprender_call if board_ok else (lambda: (False, "sin video")))

    def utf8_print():
        code = "import sys; sys.path.insert(0, r'%s'); import _common; print('Ses 2\uff1a Present Value \u00e9\u4e2d')" % HERE
        r = run(["-c", code])
        return r.returncode == 0 and "Present Value" in r.stdout, "imprime un titulo con \uff1a por una tuberia (cp1252) sin UnicodeEncodeError" if r.returncode == 0 else r.stderr[-120:]
    check("REGRESION: imprimir titulos con caracteres raros por una tuberia (Windows)", utf8_print)

    # ---------------- video-aprender: --roi y alineacion de diapositivas PDF (con casos NEGATIVOS)
    def roi_ok():
        res = {}
        for nombre, roi in (("izquierda", "0,0.15,0.5,0.8"), ("derecha", "0.55,0.15,0.4,0.8")):
            out = os.path.join(tmp, "roi_" + nombre)
            run([os.path.join(HERE, "slides_extract.py"), os.path.join(tmp, "pizarra.mp4"), "-o", out, "--roi", roi], timeout=120)
            res[nombre] = len(json.load(open(os.path.join(out, "slides.json"), encoding="utf-8"))["slides"])
        return res["izquierda"] == 5 and res["derecha"] == 1, f"region con el texto: {res['izquierda']} estados (esperado 5); region vacia: {res['derecha']} (esperado 1)"
    check("slides_extract --roi: vigila solo la region pedida", roi_ok if board_ok else (lambda: (False, "sin video")))

    def align_ok():
        import fitz
        va = importlib.import_module("video_aprender")
        temas = [["perpetuidad", "creciente", "flujo", "descuento", "valuacion", "formula", "infinito", "convergencia"],
                 ["anualidad", "periodos", "pagos", "tabla", "factor", "constante", "cuotas", "amortizacion"],
                 ["inflacion", "nominal", "real", "rendimiento", "capitalizacion", "compuesto", "precios", "deflactor"],
                 ["bonos", "cupon", "vencimiento", "tasa", "emision", "rendimiento", "duracion", "convexidad"],
                 ["opciones", "prima", "ejercicio", "volatilidad", "cobertura", "derivados", "subyacente", "delta"],
                 ["riesgo", "diversificacion", "correlacion", "portafolio", "varianza", "covarianza", "beta", "mercado"],
                 ["apalancamiento", "deuda", "capital", "estructura", "impuestos", "escudo", "costo", "quiebra"],
                 ["subasta", "oferta", "informacion", "valor", "privada", "licitacion", "comprador", "precio"]]
        doc = fitz.open()
        for t in temas:
            pg = doc.new_page(); pg.insert_text((72, 100), "Diapositiva\n" + "\n".join(t), fontsize=20)
        pdf = os.path.join(tmp, "d.pdf"); doc.save(pdf)
        pages = va.render_pdf(pdf, os.path.join(tmp, "dpages"))
        # voz sintetica: 0-60 s habla de la pagina 1, 60-120 de la 2, 120-180 de la 3 (cada frase usa 4 palabras de ese tema)
        segs = []
        for k in range(3):
            for i in range(6):
                w = temas[k]
                segs.append({"s": k * 60 + i * 10, "e": k * 60 + i * 10 + 8, "text": f"hablamos de la {w[0]} y la {w[1]} con {w[2]} y {w[3]} {w[4]}", "suspect": False})
        al, nb, _m = va.align_pages(pages, segs)
        orden = [al[k]["t0"] for k in sorted(al)]
        pos = sorted(al) == [1, 2, 3] and orden == sorted(orden) and abs(al[2]["t0"] - 60) <= 30
        # NEGATIVO: una charla sin relacion con las diapositivas (como la apertura de la clase real) no debe asignar nada con evidencia
        neg = [{"s": i * 10, "e": i * 10 + 8, "text": "la subasta del telefono fue interesante y los estudiantes compraron cosas baratas", "suspect": False} for i in range(12)]
        al2, _, _m2 = va.align_pages(pages, neg)
        # la unica diapositiva con 'subasta' es la 8: puede salir como mucho esa; nunca paginas 1-7
        neg_ok = all(k == 8 for k in al2)
        # NEGATIVO DURO: coincidencias FUERTES pero INCOHERENTES (cada ventana habla de una pagina distinta, saltando por todo el documento
        # como la charla ajena de la clase real): la puerta de coherencia debe rechazarlo todo
        salto = [0, 7, 2, 5, 1, 6, 3, 4, 7, 0, 5, 2]
        inc = [{"s": i * 30, "e": i * 30 + 25, "text": " ".join(f"{temas[pg][k]} {temas[pg][k + 1]}" for pg in [salto[i]] for k in (0, 2, 4)), "suspect": False} for i in range(12)]
        al3, _, m3 = va.align_pages(pages, inc)
        coh_ok = not al3 and (m3.get("coherencia") is not None and m3["coherencia"] < 0.7)
        return pos and neg_ok and coh_ok, f"positivo: paginas {sorted(al)} en orden temporal={orden == sorted(orden)}; negativo: {sorted(al2) or 'ninguna'}; incoherente: {sorted(al3) or 'ninguna'} (coherencia {m3.get('coherencia')})"
    check("video_aprender: alinea paginas PDF con la voz y no inventa sin evidencia", align_ok)

    def tree_kill():
        va = importlib.import_module("video_aprender")
        mk = os.path.join(tmp, "hijo_vivo.txt")
        hijo = os.path.join(tmp, "hijo.py")
        padre = os.path.join(tmp, "padre.py")
        open(hijo, "w", encoding="utf-8").write(f"import time\ntime.sleep(7)\nopen(r'{mk}', 'w').write('x')\n")
        open(padre, "w", encoding="utf-8").write(f"import subprocess, sys, time\nsubprocess.Popen([sys.executable, r'{hijo}'])\ntime.sleep(60)\n")
        t0 = time.time()
        r = va.run_tree([padre], 2)
        dt = time.time() - t0
        time.sleep(9)                                  # el hijo escribiria su marca a los 7 s si siguiera vivo
        vivo = os.path.exists(mk)
        return r is None and dt < 10 and not vivo, f"vencio a los {dt:.1f} s: {r is None}; el proceso hijo {'SOBREVIVIO (huerfano)' if vivo else 'fue cerrado'}"
    check("REGRESION: el tiempo limite cierra tambien a los procesos hijos (no deja ffmpeg huerfano)", tree_kill)

    def beatgrid_ok():
        import wave, numpy as np
        bg = importlib.import_module("beat_grid")
        sr, T0, ph0, dur = 22050, 60 / 122.0, 0.2, 16
        x = np.zeros(int(sr * dur), dtype=np.float32)
        k = 0
        while ph0 + k * T0 < dur - 0.3:
            i = int((ph0 + k * T0) * sr)
            n = int(0.12 * sr)
            tt = np.arange(n) / sr
            x[i:i + n] += (np.sin(2 * np.pi * 60 * tt) * np.exp(-tt * 28)).astype(np.float32)   # bombo sintetico
            k += 1
        x += np.random.default_rng(3).normal(0, 0.01, len(x)).astype(np.float32)
        r = bg.fit(x, 80, 170)
        err_ph = ((r["t0"] - ph0 + T0 / 2) % T0) - T0 / 2
        # REGRESION: la autocorrelacion gruesa daba 123 BPM (lag entero de 23 ms): el ajuste fino debe dar 122.0
        return abs(r["bpm"] - 122.0) < 0.12 and abs(err_ph) < 0.02, f"BPM {r['bpm']:.2f} (real 122.00), fase {err_ph * 1000:+.0f} ms"
    check("REGRESION: beat_grid ajusta el compas a 0.1 BPM (la autocorrelacion gruesa se desviaba 1 BPM)", beatgrid_ok)

    def approved_rules():
        mem = os.path.join(tmp, "mem_aprobados")
        env = dict(os.environ, VEA_MEMORY_DIR=mem)
        base = [os.path.join(HERE, "save_approved.py"), "add", "--name", "Prueba", "--project", tmp, "--piece", "Reel", "--format", "1080x1920", "--duration", "10",
                "--route", "musica-al-compas", "--engine", "hyperframes", "--message", "m", "--structure", "a > b", "--recipe", "r", "--good", "algo bueno", "--tags", "reel,musica"]
        sin = run(base + ["--quote", ""], env=env)                                    # sin cita: debe rechazar
        sin_leccion = run([x for x in base if x not in ("--good", "algo bueno")] + ["--quote", "genial, aprobado"], env=env)  # sin lecciones: debe rechazar
        con = run(base + ["--quote", "genial, aprobado", "--open", "con o sin empuje"], env=env)
        sug = run([os.path.join(HERE, "save_approved.py"), "suggest", "--route", "musica-al-compas"], env=env)
        rec = run([os.path.join(HERE, "save_approved.py"), "recipe", "V001"], env=env)
        ok = (sin.returncode != 0 and sin_leccion.returncode != 0 and con.returncode == 0 and "V001" in sug.stdout
              and "genial, aprobado" in rec.stdout and "con o sin empuje" in rec.stdout)
        return ok, f"sin cita rechaza={sin.returncode != 0}; sin lecciones rechaza={sin_leccion.returncode != 0}; con cita guarda={con.returncode == 0}; suggest/recipe ok={'V001' in sug.stdout}"
    check("save_approved: un video solo se aprueba con la cita del usuario y guarda lo sin decidir", approved_rules)

    def approved_suggest_none():
        mem = os.path.join(tmp, "mem_vacia")
        r = run([os.path.join(HERE, "save_approved.py"), "suggest", "--route", "inexistente", "--tag", "x"], env=dict(os.environ, VEA_MEMORY_DIR=mem))
        return r.returncode == 0 and "Ningún" in r.stdout.replace("Ning�n", "Ningún"), "sin coincidencias no falla ni inventa (REGRESION: suggest sin un filtro fallaba con TypeError)"
    check("REGRESION: save_approved suggest con un solo filtro no revienta", approved_suggest_none)

    def motion_ok():
        r = run([os.path.join(HERE, "motion_energy.py"), base, "--min-run", "0.5"], timeout=120)
        return r.returncode == 0 and "tramos quietos" in r.stdout and "movimiento medio" in r.stdout, "reporta movimiento por segundo y tramos quietos (el video sintetico tiene dos colores fijos)"
    check("motion_energy: mide movimiento por segundo y tramos quietos", motion_ok)

    # ---------------- v1.5: plan, sincronia, comparacion con referencia, guion alineado (de las fuentes de motion graphics, 2026-11)
    def sync_ok():
        import wave
        import numpy as np
        sr = 16000
        x = np.zeros(sr * 6)
        rng = np.random.default_rng(1)
        for tt in (1.0, 2.03, 3.0, 4.5):  # golpes de ruido de 30 ms; el 2.o llega 30 ms tarde respecto al cue de 2.0
            n = int(0.03 * sr); i = int(tt * sr)
            x[i:i + n] += rng.standard_normal(n) * np.exp(-np.arange(n) / (0.006 * sr)) * 0.6
        x += rng.standard_normal(len(x)) * 0.003
        wav = os.path.join(tmp, "golpes.wav")
        w = wave.open(wav, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
        cues = os.path.join(tmp, "cues.json")
        json.dump([1.0, 2.0, 3.2], open(cues, "w"))
        out = os.path.join(tmp, "sync.json")
        r = run([os.path.join(HERE, "sync_audit.py"), wav, "--cues", cues, "--json", out], timeout=120)
        d = json.load(open(out)) if os.path.exists(out) else {}
        det = {c["id"]: c for c in d.get("detalle", [])}
        c1 = det.get("c1", {}).get("offset_ms")
        ok = (r.returncode == 0 and 3 <= d.get("golpes_detectados", 0) <= 6 and det.get("c0", {}).get("estado") == "ok"
              and c1 is not None and abs(c1 - 30) <= 12 and det.get("c1", {}).get("estado") == "ok" and det.get("c2", {}).get("estado") != "ok")
        return ok, f"{d.get('golpes_detectados')} golpes (4 reales); offset del cue 2 = {c1} ms (30 reales); cue sin golpe cerca = {det.get('c2', {}).get('estado')}"
    check("sync_audit: mide el offset de cada golpe y no da por buena una sincronia falsa", sync_ok)

    def compare_ok():
        def mk(name, st):
            p = os.path.join(tmp, name)
            ff(["-f", "lavfi", "-i", f"color=c=white:s=320x240:r=25:d=4,fade=t=in:st={st}:d=1", "-pix_fmt", "yuv420p", p])
            return p
        ref, late, same = mk("cmp_ref.mp4", 1.0), mk("cmp_late.mp4", 1.2), mk("cmp_same.mp4", 1.0)
        j1, j2 = os.path.join(tmp, "cmp1.json"), os.path.join(tmp, "cmp2.json")
        r1 = run([os.path.join(HERE, "frame_compare.py"), "compare", ref, late, "--json", j1], timeout=120)
        r2 = run([os.path.join(HERE, "frame_compare.py"), "compare", ref, same, "--json", j2], timeout=120)
        a, b = json.load(open(j1)), json.load(open(j2))
        ok = (r1.returncode == 1 and abs(a["error_tiempo_s"]["inicio"] - 0.2) <= 0.05 and a["desfase_optimo_fotogramas"] == 5 and a["veredicto"] == "NO COINCIDE"
              and r2.returncode == 0 and b["veredicto"] == "COINCIDE")
        return ok, f"clon 0.2 s tarde: error de inicio {a['error_tiempo_s']['inicio']} s, desfase optimo {a['desfase_optimo_fotogramas']} fot.; clon identico: {b['veredicto']}"
    check("frame_compare: detecta un clon que arranca tarde y acepta uno identico", compare_ok)

    def loop_ok():
        quiet = os.path.join(tmp, "loop_quiet.mp4")
        ff(["-f", "lavfi", "-i", "color=c=gray:s=320x240:r=20:d=2", "-pix_fmt", "yuv420p", quiet])
        j = os.path.join(tmp, "loop.json")
        r = run([os.path.join(HERE, "frame_compare.py"), "loop", quiet, "--json", j], timeout=60)
        d = json.load(open(j))
        r2 = run([os.path.join(HERE, "frame_compare.py"), "loop", base, "--fps", "20"], timeout=60)
        return d["costura"] <= 0.3 and d["excursion"] < 0.7 and r.returncode == 0 and r2.returncode == 1, f"quieto: costura {d['costura']}, excursion {d['excursion']}; base con cortes: sale con codigo 1 (costura alta)"
    check("frame_compare loop: distingue un bucle cerrado/quieto de uno con salto", loop_ok)

    def lint_ok():
        bad = os.path.join(tmp, "plan_malo.md")
        good = os.path.join(tmp, "plan_bueno.md")
        open(bad, "w", encoding="utf-8").write("| tiempo | objeto | acción | cámara | texto |\n|---|---|---|---|---|\n"
                                              "| 0-3 | título | aparece | empuje | una frase demasiado larga para leerse en pantalla |\n"
                                              "| 3-6 | tarjeta | muestra | empuje | |\n| 6-9 | fondo | entra | empuje | |\n")
        open(good, "w", encoding="utf-8").write("| tiempo | objeto | acción | cámara | texto |\n|---|---|---|---|---|\n"
                                               "| 0-3 | una mano | rasga la bolsa | parada | pan con moho |\n"
                                               "| 3-6 | una rebanada | se llena de motas verdes | empuje lento | |\n"
                                               "| 6-9 | un frasco | se cierra con tapa | paneo | |\n"
                                               "| 9-12 | el congelador | recibe la bolsa | parada | guárdalo frío |\n")
        rb = run([os.path.join(HERE, "storyboard_lint.py"), bad], timeout=30)
        rg = run([os.path.join(HERE, "storyboard_lint.py"), good], timeout=30)
        ok = rb.returncode == 1 and "ROJO" in rb.stdout and "maquetaci" in rb.stdout and rg.returncode == 0 and "VERDE" in rg.stdout
        return ok, f"plan malo: exit {rb.returncode} (esperado 1); plan bueno: exit {rg.returncode} (esperado 0)"
    check("storyboard_lint: marca planos sin objeto/accion/texto largo y deja pasar un plan sano", lint_ok)

    def align_ok():
        al = importlib.import_module("align_script")
        heard = [{"s": 0.1, "e": 0.4, "w": "Hola"}, {"s": 0.5, "e": 0.8, "w": "esto"}, {"s": 0.8, "e": 0.9, "w": "es"}, {"s": 0.9, "e": 1.1, "w": "una"},
                 {"s": 1.1, "e": 1.6, "w": "pruebda"}, {"s": 1.7, "e": 1.8, "w": "de"}, {"s": 1.8, "e": 2.3, "w": "veinte"}, {"s": 2.3, "e": 2.4, "w": "eh"},
                 {"s": 2.6, "e": 3.0, "w": "palabras"}, {"s": 3.1, "e": 3.2, "w": "de"}, {"s": 3.2, "e": 3.6, "w": "sonido"}]
        res = al.build("Hola, esto es una prueba de {20|veinte} palabras [#fin] de sonido.", heard)
        w20 = [w for w in res["words"] if w["text"] == "20"][0]
        neg = al.build("Mañana lloverá en toda la costa del Caribe durante la tarde", heard)
        ok = (res["matchRate"] == 1.0 and abs(res["marks"].get("fin", 0) - 3.1) < 1e-6 and abs(w20["e"] - 2.3) < 1e-6 and neg["matchRate"] < 0.5)
        return ok, f"matchRate {res['matchRate']}; marcador 'fin' en {res['marks'].get('fin')} s; '20' dice 'veinte' y NO se traga la palabra oida de mas ('eh'); guion ajeno: matchRate {neg['matchRate']} (< 0.5)"
    check("align_script: une el guion con los tiempos de Whisper, corrige mal oidos y detecta un guion ajeno", align_ok)

    def numeros_ok():
        al = importlib.import_module("align_script")
        a = al.num_es(35), al.num_es(2026), al.num_es(100), al.num_es(1250), al.expand_digits("5%"), al.expand_digits("1.250")
        heard = [{"s": 0.0, "e": 0.3, "w": "Cuesta"}, {"s": 0.3, "e": 0.9, "w": "35"}, {"s": 0.9, "e": 1.4, "w": "euros"}]
        res = al.build("Cuesta 35 euros", heard)
        ok = (a[0] == ["treinta", "y", "cinco"] and a[1] == ["dos", "mil", "veintiseis"] and a[2] == ["cien"] and a[3] == ["mil", "doscientos", "cincuenta"]
              and a[4] == ["cinco", "por", "ciento"] and a[5] == a[3] and res["matchRate"] == 1.0)
        return ok, f"35 = {' '.join(a[0])}; 2026 = {' '.join(a[1])}; Whisper oye '35' y el guion dice '35': matchRate {res['matchRate']}"
    check("align_script: lee las cifras en espanol (el guion y lo que oyo Whisper)", numeros_ok)

    def glitch_ok():
        flash = os.path.join(tmp, "g_flash.mp4")
        clean = os.path.join(tmp, "g_clean.mp4")
        black = os.path.join(tmp, "g_black.mp4")
        ff(["-f", "lavfi", "-i", "testsrc2=s=320x240:r=25:d=3,drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='eq(n,45)'", "-pix_fmt", "yuv420p", flash])
        ff(["-f", "lavfi", "-i", "testsrc2=s=320x240:r=25:d=3", "-pix_fmt", "yuv420p", clean])
        ff(["-f", "lavfi", "-i", "color=c=black:s=320x240:r=25:d=2", "-pix_fmt", "yuv420p", black])
        jf, jc, jb = (os.path.join(tmp, n) for n in ("gf.json", "gc.json", "gb.json"))
        rf = run([os.path.join(HERE, "glitch_scan.py"), flash, "--json", jf], timeout=60)
        rc = run([os.path.join(HERE, "glitch_scan.py"), clean, "--json", jc], timeout=60)
        rb = run([os.path.join(HERE, "glitch_scan.py"), black, "--json", jb], timeout=60)
        f, c, b = json.load(open(jf)), json.load(open(jc)), json.load(open(jb))
        ok = (rf.returncode == 1 and len(f["flashes"]) == 1 and abs(f["flashes"][0]["t"] - 1.8) < 0.05 and rc.returncode == 0 and not c["flashes"]
              and rb.returncode == 1 and b["fotograma0"]["plano_o_negro"])
        return ok, f"flash de 1 fotograma en {f['flashes'][0]['t'] if f['flashes'] else None} s (real 1.8); video limpio sin flashes; negro = fotograma 0 plano"
    check("glitch_scan: encuentra un flash de un fotograma y un fotograma 0 negro, sin falsos positivos", glitch_ok)

    def voz_texto_ok():
        vl = importlib.import_module("voz_local")
        ch = vl.spoken_text("> nota\nHola, mundo. [#clave] Segunda frase con {20|veinte} cosas.\n[pause 0.5]\n\nOtro parrafo.\n")
        textos = [c[0] for c in ch]
        gaps = [round(c[1], 2) for c in ch]
        ok = (textos == ["Hola, mundo.", "Segunda frase con veinte cosas.", "Otro parrafo."] and gaps == [0.0, 0.3, 1.05])
        return ok, f"frases {textos}; pausas {gaps} (usa la forma hablada, sin marcadores ni notas)"
    check("voz_local: el guion se trocea en frases con la forma hablada, sin marcadores ni notas", voz_texto_ok)
    for nombre, prueba in AUDIO_TESTS + REMOTO_TESTS:
        check(nombre, prueba)

    def entrega_ok():
        # fondo #0a0a0a bien etiquetado (BT.709/TV), el mismo sin etiquetas, y un bucle que salta
        tag = os.path.join(tmp, "e_tag.mp4"); untag = os.path.join(tmp, "e_untag.mp4"); jump = os.path.join(tmp, "e_jump.mp4")
        ff(["-f", "lavfi", "-i", "color=c=0x0a0a0a:s=320x180:r=30:d=2", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-c:v", "libx264", tag])
        ff(["-f", "lavfi", "-i", "color=c=0x0a0a0a:s=320x180:r=30:d=2", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-c:v", "libx264", "-x264-params", "colorprim=undef:transfer=undef:colormatrix=undef", untag])
        ff(["-f", "lavfi", "-i", "color=c=red:s=320x180:r=30:d=1", "-f", "lavfi", "-i", "color=c=blue:s=320x180:r=30:d=1",
            "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-pix_fmt", "yuv420p", jump])
        script = os.path.join(HERE, "verify_entrega.py")
        r_ok = run([script, tag, "--duration", "2", "--bg", "10,10,10", "--loop"], timeout=60)
        r_bg = run([script, tag, "--duration", "2", "--bg", "23,23,23"], timeout=60)
        r_un = run([script, untag, "--duration", "2", "--bg", "10,10,10"], timeout=60)
        r_dur = run([script, tag, "--duration", "3"], timeout=60)
        r_jump = run([script, jump, "--loop"], timeout=60)
        ok = (r_ok.returncode == 0 and r_bg.returncode == 1 and "FALLA" in r_bg.stdout
              and r_un.returncode == 0 and "AVISO" in r_un.stdout and "NO trae etiquetas" in r_un.stdout
              and r_dur.returncode == 1 and r_jump.returncode == 1 and "SALTA" in r_jump.stdout)
        return ok, "fondo correcto pasa; fondo equivocado, duración equivocada y bucle con salto fallan; sin etiquetas avisa y no falla"
    check("verify_entrega: decodifica el fondo, la duración, las etiquetas de color y la costura del bucle", entrega_ok)

    def musica_edit_ok():
        import numpy as np
        wav = os.path.join(tmp, "click.wav"); editj = os.path.join(tmp, "music_edit.json"); outw = os.path.join(tmp, "music_edit.wav")
        sr, bars, bl = 44100, 16, 2.0
        x = np.zeros(int(sr * (0.5 + bars * bl)), dtype=np.float32)
        for k in range(bars * 4):
            i = int((0.5 + k * 0.5) * sr); n = int(0.08 * sr); tt = np.arange(n) / sr
            amp = 0.9 if 4 <= k // 4 < 8 else 0.2
            x[i:i + n] += amp * np.sin(2 * np.pi * (60 if k % 4 == 0 else 800) * tt) * np.exp(-tt * 40)
        import wave
        with wave.open(wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
        json.dump({"source": wav, "out": outw, "bpm": 120, "firstDownbeat": 0.5, "beatsPerBar": 4,
                   "segments": [{"fromBar": 1, "toBar": 5, "why": "a"}, {"fromBar": 9, "toBar": 13, "why": "b"}], "joinFadeMs": 5, "fadeOutSeconds": 0.5},
                  open(editj, "w"))
        rm = run([os.path.join(HERE, "music_edit.py"), "map", wav, "--bpm", "120", "--first-downbeat", "0.5", "--bars", "10"], timeout=60)
        rc = run([os.path.join(HERE, "music_edit.py"), "cut", editj], timeout=60)
        with wave.open(outw) as w:
            dur = w.getnframes() / w.getframerate()
        lines = [l for l in rm.stdout.splitlines() if l[:6].strip().isdigit()]
        lev = [float(l.split("|")[2]) for l in lines]
        ok = (rm.returncode == 0 and rc.returncode == 0 and abs(dur - 16.0) < 0.01 and len(lev) == 10 and lev[4] - lev[0] > 8 and abs(lev[0] - lev[8]) < 1)
        return ok, f"mapa: compases 5-8 más fuertes (+{lev[4] - lev[0]:.0f} dB); corte de 2×4 compases = {dur:.3f} s (esperado 16.000)"
    check("music_edit: el mapa ve los compases fuertes y el corte por compases da la duración exacta", musica_edit_ok)

    def hs_prod():
        r = run([os.path.join(HERE, "handshake.py"), "--json"])
        d = json.loads(r.stdout)
        pr = d.get("production", {})
        hf = d.get("engines", {}).get("hyperframes", {})
        ok = all(pr.get("scripts", {}).get(n) for n in ("beat_grid.py", "motion_energy.py", "save_approved.py", "storyboard_lint.py", "frame_compare.py", "sync_audit.py", "align_script.py", "glitch_scan.py", "voz_local.py", "verify_entrega.py", "music_edit.py", "voz.py", "musica.py", "musica_claude.py", "efectos.py")) and pr.get("preflight") and "status" in hf and "env_block_git_bash" in hf
        return ok, f"production.scripts ok, preflight={pr.get('preflight')}, hyperframes.status={hf.get('status')}, videos aprobados={pr.get('approved_videos', {}).get('count')}"
    check("handshake v1.5: bloque production, scripts nuevos y HyperFrames con variables de entorno", hs_prod)

    def glosario_ok():
        va = importlib.import_module("video_aprender")
        va.GLOS = va.cargar_glosario("trading")
        try:
            a = va.fx("el modelo Garche y el exponente de Horst, el shared ratio y el esoblos del Cuckoo con tripela barrera")
            neutro = va.fx("escriba la palabra Horst y mira tu directo")        # sin contexto de Hurst no se toca
        finally:
            va.GLOS = None
        ok = all(t in a for t in ("GARCH", "exponente de Hurst", "Sharpe ratio", "stop loss", "QQQ", "triple barrera")) and "Horst" in neutro
        return ok, f"corrige los errores de oido conocidos y no toca 'Horst' fuera de contexto: {a[:70]}..."
    check("video_aprender: el glosario de trading corrige terminos mal oidos sin inventar", glosario_ok)

    def hotwords_ok():
        import inspect
        va = importlib.import_module("video_aprender")
        from faster_whisper import WhisperModel
        return ("hotwords" in inspect.signature(va.transcribe_long).parameters and "hotwords" in inspect.signature(WhisperModel.transcribe).parameters,
                "el vocabulario va como hotwords (initial_prompt solo actua en la 1.a ventana de 30 s con condition_on_previous_text=False)")
    check("video_aprender: el vocabulario llega al reconocedor como hotwords", hotwords_ok)

    def muestreo_ok():
        va = importlib.import_module("video_aprender")
        out_m = os.path.join(tmp, "muestreo_test")
        r = va.muestrear(base, out_m, None, 6.0, 3)
        files = [os.path.join(out_m, m["file"]) for m in r["fotogramas"]]
        return (len(files) == 3 and all(os.path.exists(f) and os.path.getsize(f) > 500 for f in files) and os.path.exists(os.path.join(out_m, r["hoja"])),
                f"{len(files)} fotogramas nitidos + hoja de contacto (pantalla sin estados estables: persona/camara)")
    check("video_aprender: el muestreo de fotogramas genera imagenes y hoja de contacto", muestreo_ok)

    def lote_ok():
        fuentes = os.path.join(tmp, "fuentes.txt")
        open(fuentes, "w", encoding="utf-8").write("# prueba" + chr(10) + base + chr(10) + chr(10) + gap + chr(10))
        out_l = os.path.join(tmp, "lote_test")
        args = [os.path.join(HERE, "aprender_lote.py"), fuentes, "-o", out_l, "--prefijo", "t", "--pausa", "0", "--extra", "--no-transcribe --sin-pantalla"]
        dry = run(args + ["--dry-run"], timeout=60)
        r1 = run(args, timeout=240)
        res = os.path.join(out_l, "lote-resumen.md")
        txt = open(res, encoding="utf-8").read() if os.path.exists(res) else ""      # se lee ANTES de la 2.a corrida (la reescribe con "ya estaba")
        r2 = run(args, timeout=240)
        ok = (dry.returncode == 0 and "DRY-RUN" in dry.stdout and r1.returncode == 0 and txt.count("| OK |") == 2 and r2.returncode == 0 and r2.stdout.count("ya procesado") == 2)
        return ok, ("dry-run ok, 2 fuentes procesadas (resumen con 2 OK), segunda corrida salta las 2 ya hechas" if ok else f"dry={dry.returncode} r1={r1.returncode} OK={txt.count(chr(124) + chr(32) + chr(79) + chr(75))} r2skip={r2.stdout.count(chr(121) + chr(97) + chr(32) + chr(112))} err={(r1.stderr or r1.stdout)[-160:]!r}")
    check("aprender_lote: procesa varias fuentes, escribe el resumen y es reanudable", lote_ok)

    # ---------------- handshake
    def hs():
        r = run([os.path.join(HERE, "handshake.py"), "--json"])
        d = json.loads(r.stdout)
        md = open(os.path.join(os.path.dirname(HERE), "SKILL.md"), encoding="utf-8").read()
        m = re.search(r"\(v(\d+\.\d+)\)", md)
        same = bool(m) and d.get("skill_version", "").startswith(m.group(1))
        return r.returncode == 0 and "video_understanding" in d and same, f"handshake {d.get('skill_version')} vs SKILL.md v{m.group(1) if m else '?'}; ready={d.get('video_understanding', {}).get('ready')}"
    check("handshake: capacidades y version = SKILL.md", hs)

    # ---------------- opcionales
    if a.voz:
        kpy = os.path.join(os.path.expanduser("~"), ".gui-skills", "kokoro", "venv", "Scripts", "python.exe")
        def voz_real():
            if not os.path.exists(kpy):
                return False, "Kokoro no instalado (ver references/narracion-y-demos.md sec. 4)"
            g = os.path.join(tmp, "guion_voz.txt")
            open(g, "w", encoding="utf-8").write("Hola, esto es una prueba de voz local. El bot opera con cinco controles de riesgo.\n")
            r = subprocess.run([kpy, os.path.join(HERE, "voz_local.py"), g, "-o", os.path.join(tmp, "voz_out"), "--voice", "em_alex", "--align"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
            m = re.search(r"matchRate ([\d.]+)", r.stdout)
            rate = float(m.group(1)) if m else 0.0
            return rate >= 0.75 and os.path.exists(os.path.join(tmp, "voz_out", "voz.wav")), f"matchRate {rate} (Whisper entiende la voz local; >= 0.75); no se puede oir desde aqui"
        check("voz_local (Kokoro): genera la voz y Whisper la entiende", voz_real)
    if a.speech or a.whisper:
        wav = os.path.join(tmp, "habla.wav")
        ps1 = os.path.join(tmp, "tts.ps1")
        open(ps1, "w", encoding="utf-8").write(
            "Add-Type -AssemblyName System.Speech\n$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
            f"$s.SetOutputToWaveFile('{wav}')\n$s.Speak('This is a test of the voice activity detector. One. Two. Three. The quick brown fox jumps over the lazy dog.')\n$s.Dispose()\n")
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1], capture_output=True)
        if os.path.exists(wav) and os.path.getsize(wav) > 1000:
            def vad_speech():
                j = os.path.join(tmp, "vad_sp.json")
                run([os.path.join(HERE, "vad_segments.py"), wav, "-o", j])
                v = json.load(open(j, encoding="utf-8"))
                return v["speech_ratio"] > 0.5, f"speech_ratio {v['speech_ratio']} sobre voz sintetica"
            check("vad_segments: detecta voz sintetica (SAPI)", vad_speech)

            def carve():
                bed = os.path.join(tmp, "ruido.wav")
                ff(["-f", "lavfi", "-i", "anoisesrc=color=pink:duration=14:amplitude=0.5:sample_rate=48000", "-ac", "2", bed])
                outm = os.path.join(tmp, "mezcla.wav")
                t0 = time.time()
                r = run([os.path.join(HERE, "carve_music.py"), "--voice", wav, "--bed", bed, "-o", outm, "--strength", "0.8", "--verify"], timeout=150)
                dt = time.time() - t0
                m = {k: float(v) for k, v in re.findall(r"^\s+(graves|medios|agudos)\s+([+-]?\d+\.\d)", r.stdout, re.M)}
                ok = r.returncode == 0 and len(m) == 3 and m["medios"] <= -4 and abs(m["graves"]) <= 2.5 and abs(m["agudos"]) <= 2.5 and dt < 60
                return ok, f"medios {m.get('medios')} dB, graves {m.get('graves')}, agudos {m.get('agudos')}, {dt:.0f} s (limite 60 s: guarda contra el bloqueo de alimiter)"
            check("carve_music: baja solo la banda de la voz y no se cuelga", carve)
            if a.whisper:
                vid = os.path.join(tmp, "habla.mp4")
                ff(["-f", "lavfi", "-i", "color=c=gray:s=320x240:r=30:d=8", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", vid])
                o3 = os.path.join(tmp, "map_sp")
                run([os.path.join(HERE, "video_understand.py"), vid, "-o", o3, "--lang", "en", "--budget", "4"])
                d3 = json.load(open(os.path.join(o3, "video-map.json"), encoding="utf-8"))
                check("video_understand + Whisper: voz fiable en voz sintetica", lambda: (d3.get("speech_seconds", 0) > 2, f"{d3.get('speech_seconds')} s de voz fiable"))
        else:
            print("  OMITIDA  voz sintetica: no hay voz SAPI disponible en este Windows")

    if a.network:
        r = run([os.path.join(HERE, "fetch_reference.py"), "info", "https://www.youtube.com/watch?v=YE7VzlLtp-4", "-o", os.path.join(tmp, "ref_net")])
        check("fetch_reference info (YouTube, red)", lambda: (r.returncode == 0 and "Big Buck Bunny" in r.stdout, (r.stdout.strip().splitlines() or [r.stderr[-100:]])[0][:100]))

    if a.hyperframes:
        node = shutil.which("node")
        ver = subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip() if node else ""
        check("HyperFrames: Node >= 22", lambda: (bool(ver) and int(ver.lstrip("v").split(".")[0]) >= 22, ver or "node no encontrado"))
        shells = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "ms-playwright", "chromium_headless_shell-*", "chrome-headless-shell-win64", "chrome-headless-shell.exe"))
        check("HyperFrames: chrome-headless-shell de Playwright", lambda: (bool(shells), shells[-1] if shells else "no encontrado (ver references/engine-hyperframes.md)"))

    # ---------------- resumen
    bad = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} pruebas OK  ({sum(r[3] for r in RESULTS):.0f} s)")
    if a.keep:
        print("carpeta conservada:", tmp)
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    if bad:
        print("FALLAN:", "; ".join(r[0] for r in bad))
        sys.exit(1)


if __name__ == "__main__":
    main()
