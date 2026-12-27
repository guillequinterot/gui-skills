#!/usr/bin/env python
"""Manda voz, musica o render a otro equipo por SSH, lo deja corriendo alla y trae el resultado sin sobrescribir.

  python remoto.py comprobar [--para voz|musica|render] [--voz CLAVE|--genero G] [--motor M] [--align]
  python remoto.py lanzar voz guion.txt --tema intro [--voz CLAVE|--genero G] [--seed N] [--align]
  python remoto.py lanzar musica --tema intro --motor ace --prompt "instrumental calida" [--duracion 20] [--seed N]
  python remoto.py lanzar musica --tema intro --motor claude --pieza calida [--duracion 20]
  python remoto.py lanzar render --tema intro --motor ffmpeg --entrada "mi video.mp4" -- -i "entrada/mi video.mp4" salida/out.mp4
  python remoto.py lanzar render --tema intro --motor mezclar --entrada imagen.mp4 --entrada voz.wav -- --video entrada/imagen.mp4 --voz entrada/voz.wav -o salida/pieza.mp4
  python remoto.py lanzar render --tema intro --motor shotcut --proyecto corte.mlt [--salida video.mp4] [-- crf=20]
  python remoto.py lanzar render --tema intro --motor effectcraft --proyecto pieza.ecproj [--comp Main] [--salida video.mp4]
  python remoto.py estado [TRABAJO]
  python remoto.py traer TRABAJO [--destino CARPETA]    # recupera lo que no llego solo
  python remoto.py limpiar TRABAJO [--si-borrar]        # solo un trabajo ya traido; sin la bandera no borra nada
Todos admiten --dry-run (dice que haria, sin conectarse).

El resultado llega SOLO: `lanzar` deja en este equipo un proceso sin ventana que espera y lo trae a --destino (sin el,
<recibidos>/AAAA-MM-DD-tema). Con --esperar `lanzar` no devuelve hasta que llega; con --sin-traer no se trae.
Se comprueban tamano y sha256, nunca se sobrescribe y el original queda alla hasta `limpiar`.
Estado `alerta` (codigo 4, solo voz): la voz llega igual, con ALERTA-VOZ.txt, porque Whisper oyo algo distinto al guion.
Con --proyecto viajan los archivos que el proyecto usa (se reescribe una copia); las fuentes de letra no viajan.

`comprobar` sale siempre con 0; la primera palabra dice que hacer: LISTO (va al equipo remoto) o, para hacerlo local,
FALTA, APAGADO, SIN_CONFIG, DESACTIVADO. Sin --para lista cada motor: LISTO o PARCIAL.

Ajustes en ~/.gui-skills/config.json (nunca en el repo):
  remoto_host          nombre o alias SSH del equipo (con llave: no se piden contrasenas)
  remoto_trabajos      carpeta absoluta de trabajos en ese equipo
  remoto_python        Python de ese equipo (por defecto `python`)
  remoto_ssh           ejecutable de ssh local (por defecto `ssh`; `remoto_scp`, el scp de la misma carpeta)
  remoto_activo        false lo desactiva (tambien la variable VEA_REMOTO=0)
  remoto_tiempo_limite segundos que puede tardar `comprobar` (por defecto 10, maximo 10)
  remoto_recibidos     carpeta de este equipo a la que llegan los resultados sin --destino
                       (por defecto <Escritorio>/Audio-y-Render/recibidos)
Las rutas de los motores las lee el equipo remoto de SU config.json (ver remoto_equipo.py).
"""
import argparse
import contextlib
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _common import config_valor  # noqa: E402
import remoto_args  # noqa: E402
import remoto_equipo  # noqa: E402
import remoto_proyecto  # noqa: E402
import voz  # noqa: E402

# topes de la espera: entre preguntas, total, y seguidos sin conexion
PAUSA_S, PAUSA_MAX_S, ESPERA_MAX_S, SIN_CONEXION_MAX_S = 3, 30, 24 * 3600, 3600


class SinConexion(Exception):
    pass


class Fallo(Exception):
    pass


def escritorio():
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as k:
                return os.path.expandvars(winreg.QueryValueEx(k, "Desktop")[0])
        except OSError:
            pass
    return os.path.join(os.path.expanduser("~"), "Desktop")


def carpeta_local():
    """Lo que este equipo recuerda de cada trabajo lanzado (destino, registro de la espera), junto a config.json."""
    cfg = os.environ.get("GUI_SKILLS_CONFIG") or os.path.join(os.path.expanduser("~"), ".gui-skills", "config.json")
    return os.path.join(os.path.dirname(os.path.abspath(cfg)), "remoto")


def ficha_local(nombre):
    return os.path.join(carpeta_local(), nombre + ".json")


def ajustes():
    ssh = config_valor("remoto_ssh", "VEA_REMOTO_SSH") or "ssh"
    carpeta, nombre = os.path.split(ssh)
    scp = config_valor("remoto_scp") or (os.path.join(carpeta, nombre.replace("ssh", "scp")) if carpeta else "scp")
    activo = os.environ.get("VEA_REMOTO", config_valor("remoto_activo"))
    return {"host": config_valor("remoto_host", "VEA_REMOTO_HOST"), "ssh": ssh, "scp": scp,
            "python": config_valor("remoto_python") or "python", "trabajos": (config_valor("remoto_trabajos") or "").rstrip("/\\"),
            "limite": max(1, min(10, float(config_valor("remoto_tiempo_limite") or 10))),
            "activo": str(activo).strip().lower() not in ("0", "false", "no"),
            "recibidos": config_valor("remoto_recibidos") or os.path.join(escritorio(), "Audio-y-Render", "recibidos")}


def sin_config(c):
    return [k for k, v in (("remoto_host", c["host"]), ("remoto_trabajos", c["trabajos"])) if not v]


class Transporte:
    """ssh y scp. Las pruebas la sustituyen por una que trabaja en una carpeta local."""

    def __init__(self, c):
        self.c = c

    def opciones(self, conectar=8):
        return ["-o", "BatchMode=yes", "-o", f"ConnectTimeout={conectar}", "-o", "ServerAliveInterval=15"]

    def cmd_agente(self, conectar=8):
        return [self.c["ssh"]] + self.opciones(conectar) + [self.c["host"], f'"{self.c["python"]}" -']

    def programa(self, orden):
        with open(os.path.join(HERE, "remoto_equipo.py"), encoding="utf-8") as f:
            return f.read() + "\nresponder(%r)\n" % json.dumps(orden)

    def agente(self, orden, limite=120):
        try:
            r = subprocess.run(self.cmd_agente(max(3, min(8, int(limite) // 3))), input=self.programa(orden).encode("utf-8"),
                               capture_output=True, timeout=limite, creationflags=remoto_equipo.SIN_VENTANA)
        except subprocess.TimeoutExpired:
            raise SinConexion(f"no respondio en {limite:.0f} s")
        except OSError as e:
            raise SinConexion(f"no se pudo ejecutar {self.c['ssh']}: {e}")
        for linea in r.stdout.decode("utf-8", "replace").splitlines():
            if linea.startswith(remoto_equipo.MARCA):
                respuesta = json.loads(linea[len(remoto_equipo.MARCA):])
                if not respuesta.pop("ok"):
                    raise Fallo(respuesta["error"])
                return respuesta
        detalle = r.stderr.decode("utf-8", "replace").strip()[-300:]
        if r.returncode == 255:
            raise SinConexion(detalle or "ssh no pudo conectar")
        raise Fallo(f"el equipo remoto no contesto (revisa remoto_python): {detalle}")

    def _scp(self, args):
        r = subprocess.run([self.c["scp"], "-q", "-p"] + self.opciones() + args, capture_output=True, stdin=subprocess.DEVNULL,
                           creationflags=remoto_equipo.SIN_VENTANA)
        if r.returncode:
            raise Fallo("fallo la copia: " + r.stderr.decode("utf-8", "replace").strip()[-300:])

    def subir(self, origenes, destino):          # -r: una entrada puede ser una carpeta
        self._scp(["-r"] + list(origenes) + [f"{self.c['host']}:{destino}/"])

    def bajar(self, origen, destino):
        self._scp([f"{self.c['host']}:{origen}", destino])


# ---------------- que necesita cada motor en el equipo remoto

def requisitos_voz(v, align=False):
    if v["motor"] == "kokoro":
        r = [("kokoro", "venv/Scripts/python.exe"), ("kokoro", "models/kokoro-v1.0.onnx"), ("kokoro", "models/voices-v1.0.bin")]
    else:
        r = [("config", clave) for clave, _ in voz.rutas(v["motor"])]
    return r + [("programa", "ffmpeg")] + ([("modulos", ["faster_whisper"])] if align else [])


def motores():
    """Todos los motores, con un nombre legible."""
    m = {}
    for v in voz.VOCES:
        if v["motor"] != "magnific":
            m.setdefault("voz " + v["motor"], requisitos_voz(v))
    m["musica ace"] = [("config", "audio_cpp_musica_cli"), ("config", "ace_step_model"), ("programa", "ffmpeg")]
    m["musica claude"] = [("modulos", ["numpy", "soundfile"]), ("programa", "ffmpeg")]
    m["render ffmpeg"] = [("programa", "ffmpeg")]
    m["render mezclar"] = [("modulos", ["numpy"]), ("programa", "ffmpeg")]
    m["render hyperframes"] = [("programa", "hyperframes"), ("programa", "node"), ("programa", "ffmpeg")]
    m["render shotcut"] = [("programa", "melt")]
    m["render effectcraft"] = [("programa", "effectcraft-cli")]
    return m


def pedidos(para=None, clave_voz=None, genero=None, motor=None, align=False):
    """Los motores que hacen falta para un tipo de trabajo (sin --para, todos)."""
    todos = motores()
    if not para:
        return todos
    if para == "voz":
        v = voz.elegir(clave_voz, genero)
        if v["motor"] == "magnific":
            raise Fallo("ElevenLabs va por Magnific desde este equipo, no se manda al remoto")
        return {f"voz {v['clave']}": requisitos_voz(v, align)}
    motor = motor or ("ace" if para == "musica" else "ffmpeg")
    if f"{para} {motor}" not in todos:
        raise Fallo(f"motor desconocido para {para}: {motor}")
    return {f"{para} {motor}": todos[f"{para} {motor}"]}


# ---------------- subcomandos

def comprobar(a, c):
    if not c["activo"]:
        print("DESACTIVADO: el equipo remoto esta desactivado; se hace en este equipo.")
        return 0
    if sin_config(c):
        print(f"SIN_CONFIG: no hay equipo remoto ({', '.join(sin_config(c))} sin definir); se hace en este equipo.")
        return 0
    m = pedidos(a.para, a.voz, a.genero, a.motor, a.align)
    orden = {"op": "comprobar", "trabajos": c["trabajos"], "motores": m}
    t = Transporte(c)
    if a.dry_run:
        print("preguntaria por: " + ", ".join(m))
        print(subprocess.list2cmdline(t.cmd_agente()))
        return 0
    try:
        r = t.agente(orden, c["limite"])
    except SinConexion as e:
        print(f"APAGADO: el equipo remoto no responde ({e}); se hace en este equipo.")
        return 0
    except Fallo as e:
        print(f"FALTA: el equipo remoto responde pero no se pudo comprobar ({e}); se hace en este equipo.")
        return 0
    faltan = {k: v for k, v in r["motores"].items() if v}
    if a.para:
        nombre, lo_que = next(iter(r["motores"].items()))
        print(f"FALTA: en el equipo remoto, para {nombre}: {'; '.join(lo_que)}. Se hace en este equipo." if lo_que
              else f"LISTO: {nombre} puede ir al equipo remoto.")
        return 0
    print("PARCIAL: el equipo remoto responde; no tiene todos los motores." if faltan else "LISTO: el equipo remoto tiene todos los motores.")
    for nombre, lo_que in r["motores"].items():
        print(f"  {'FALTA' if lo_que else 'ok   '}  {nombre}" + (": " + "; ".join(lo_que) if lo_que else ""))
    if not r["trabajos_existe"]:
        print("  la carpeta de trabajos aun no existe alla; se crea al lanzar el primero")
    return 0


def resumir(tema):
    t = unicodedata.normalize("NFKD", tema).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40].strip("-")


def preparar(a):
    """Trabajo pedido -> comando que correra alla, archivos de entrada/, requisitos y lo que viaja dentro del paquete."""
    w = {"entradas": [], "efectos": False, "extra": {}, "ficha": {}}
    if a.tipo == "voz":
        v = voz.elegir(a.voz, a.genero)
        w["req"] = pedidos("voz", a.voz, a.genero, align=a.align)
        cmd = ["{python}", "scripts/voz.py", "entrada/" + os.path.basename(a.guion), "-o", "salida", "--voz", v["clave"], "--lang", a.lang]
        w["cmd"] = cmd + (["--seed", str(a.seed)] if a.seed is not None else []) + (["--align"] if a.align else [])
        w["entradas"] = [a.guion]
        w["ficha"] = {"alerta": {"codigo": voz.ALERTA_GUION, "exige": ["salida/voz.wav", "salida/" + voz.ARCHIVO_ALERTA]}}
        return w
    if a.tipo == "musica":
        w["req"] = pedidos("musica", motor=a.motor)
        if a.motor == "ace":
            if not a.prompt:
                raise Fallo("--motor ace necesita --prompt")
            cmd = ["{python}", "scripts/musica.py", "ace", "--prompt", a.prompt, "--duracion", f"{a.duracion or 20:g}", "-o", "salida/ace.wav"]
            cmd += (["--seed", str(a.seed)] if a.seed is not None else []) + (["--backend", a.backend] if a.backend else [])
        else:
            if not a.pieza:
                raise Fallo("--motor claude necesita --pieza (calida, tecnologia o tranquila)")
            cmd = ["{python:numpy,soundfile}", "scripts/musica_claude.py", a.pieza, "--salida", f"salida/claude-{a.pieza}.wav"]
            for k in ("duracion", "tempo", "tono", "cortes"):
                if getattr(a, k) is not None:
                    cmd += [f"--{k}", str(getattr(a, k))]
        w["cmd"] = cmd
        return w
    w["req"] = pedidos("render", motor=a.motor)
    w["entradas"] = list(a.entrada)
    if a.motor in ("shotcut", "effectcraft"):
        return preparar_proyecto(a, w)
    if a.proyecto or a.comp or a.salida:
        raise Fallo("--proyecto, --comp y --salida son de los motores shotcut y effectcraft")
    if not a.resto:
        raise Fallo("faltan los argumentos del motor despues de -- (rutas relativas: entrada/... y salida/...)")
    revisar_resto(a)
    inicio = {"ffmpeg": ["{programa:ffmpeg}", "-nostdin", "-n"], "mezclar": ["{python:numpy}", "scripts/mezclar.py"],
              "hyperframes": ["{programa:hyperframes}"]}[a.motor]
    w["cmd"], w["efectos"] = inicio + a.resto, a.motor == "mezclar"
    return w


def revisar_resto(a):
    """Los argumentos libres se revisan antes de conectarse."""
    motivo = remoto_args.revisar(a.motor, a.resto)
    if motivo:
        raise Fallo(motivo)


def preparar_proyecto(a, w):
    ext = ".mlt" if a.motor == "shotcut" else ".ecproj"
    if not a.proyecto or os.path.splitext(a.proyecto)[1].lower() != ext:
        raise Fallo(f"--motor {a.motor} necesita --proyecto archivo{ext}")
    if not os.path.isfile(a.proyecto):
        raise Fallo(f"no existe el proyecto: {a.proyecto}")
    if a.comp and a.motor != "effectcraft":
        raise Fallo("--comp es del motor effectcraft")
    try:
        datos, archivos = remoto_proyecto.PREPARAR[ext](a.proyecto)
    except remoto_proyecto.ProyectoIncompleto as e:
        raise Fallo(str(e))
    tallo = os.path.splitext(os.path.basename(a.proyecto))[0]
    proyecto = (resumir(tallo) or "proyecto") + ext
    salida = a.salida or tallo + ".mp4"
    if salida != os.path.basename(salida) or salida.startswith(".") or re.search(r'[\\/:*?"<>|]', salida):
        raise Fallo("--salida es solo un nombre de archivo, sin carpetas")
    revisar_resto(a)
    w["extra"] = dict({"entrada/" + rel: origen for rel, origen in archivos.items()}, **{"entrada/" + proyecto: datos})
    if a.motor == "shotcut":            # melt: lo que venga despues de -- son propiedades de la salida y mandan
        w["cmd"] = ["{programa:melt}", proyecto, "-progress2", "-consumer", "avformat:../salida/" + salida, "real_time=-1",
                    "vcodec=libx264", "crf=18", "preset=medium", "pix_fmt=yuv420p", "acodec=aac", "ab=192k",
                    "movflags=+faststart"] + a.resto
    else:
        w["cmd"] = ["{programa:effectcraft-cli}", "render", "--project", proyecto, "--out", "../salida/" + salida,
                    "--progress"] + (["--comp", a.comp] if a.comp else []) + a.resto
    w["ficha"] = {"cwd": "entrada", "salida": "salida/" + salida}
    return w


def revisar_entradas(entradas):
    vistos = {}
    for p in entradas:
        if not os.path.exists(p):
            raise Fallo(f"no existe la entrada: {p}")
        n = os.path.basename(os.path.abspath(p))
        if not n or n.lower() in vistos:
            raise Fallo(f"dos entradas se llamarian igual alla: {n!r}")
        vistos[n.lower()] = p


def empaquetar(destino, con_efectos, extra=None):
    """El trabajo viaja con los scripts de ESTE equipo (no depende de la version que haya alla), en un solo zip."""
    ruta = os.path.join(destino, remoto_equipo.PAQUETE)
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for n in sorted(os.listdir(HERE)):
            if n.endswith(".py"):
                z.write(os.path.join(HERE, n), "scripts/" + n)
        if con_efectos:
            raiz = os.path.dirname(HERE)
            for base, _, archivos in os.walk(os.path.join(raiz, "assets", "sfx-cc0")):
                for n in archivos:
                    z.write(os.path.join(base, n), os.path.relpath(os.path.join(base, n), raiz).replace(os.sep, "/"))
        for nombre, origen in (extra or {}).items():
            if isinstance(origen, bytes):
                z.writestr(nombre, origen)
            else:                          # video, imagenes y audio ya vienen comprimidos
                z.write(origen, nombre, compress_type=zipfile.ZIP_STORED)
    return ruta


def lanzar(a, c):
    if not c["activo"]:
        raise Fallo("el equipo remoto esta desactivado: hazlo en este equipo")
    if sin_config(c):
        raise Fallo(f"no hay equipo remoto ({', '.join(sin_config(c))} sin definir): hazlo en este equipo")
    if not resumir(a.tema):
        raise Fallo("--tema necesita letras o numeros")
    w = preparar(a)
    entradas, extra = w["entradas"], w["extra"]
    revisar_entradas(entradas)
    ocupados = {n.split("/")[1].lower() for n in extra}
    for p in entradas:
        if os.path.basename(os.path.abspath(p)).lower() in ocupados:
            raise Fallo(f"la entrada {p} choca con un archivo del proyecto")
    nombre = f"{datetime.date.today().isoformat()}-{resumir(a.tema)}"
    destino = os.path.abspath(a.destino) if a.destino else None
    if a.dry_run:
        print(f"trabajo: {c['host']}:{c['trabajos']}/{nombre}")
        for p in entradas:
            print(f"  sube  {p} -> entrada/{os.path.basename(os.path.abspath(p))}")
        for n, origen in extra.items():
            print(f"  sube  {origen if isinstance(origen, str) else 'proyecto reescrito'} -> {n}")
        print("  sube  paquete.zip (scripts/" + (" y assets/sfx-cc0/" if w["efectos"] else "") + ")")
        print("  corre " + subprocess.list2cmdline(w["cmd"]))
        if not a.sin_traer:
            print("  trae  el resultado a " + (destino or os.path.join(c["recibidos"], nombre)))
        return 0
    t = Transporte(c)
    empezo = time.time()
    hecho = t.agente({"op": "crear", "trabajos": c["trabajos"], "nombre": nombre, "motores": w["req"]})
    if "faltan" in hecho:
        faltan = " | ".join(f"{k}: {'; '.join(v)}" for k, v in hecho["faltan"].items())
        raise Fallo(f"el equipo remoto no tiene lo necesario ({faltan}): hazlo en este equipo")
    nombre, ruta = hecho["nombre"], hecho["ruta"]
    try:
        with tempfile.TemporaryDirectory(prefix="remoto_") as tmp:
            t.subir([empaquetar(tmp, w["efectos"], extra)], ruta)
        if entradas:
            t.subir([os.path.abspath(p) for p in entradas], ruta + "/entrada")
    except (Fallo, OSError, KeyboardInterrupt):
        try:
            t.agente({"op": "descartar", "trabajos": c["trabajos"], "nombre": nombre})
        except (Fallo, SinConexion):
            print(f"AVISO: quedo a medias la carpeta {ruta}; borrala a mano.")
        raise
    ficha = dict(w["ficha"], tipo=a.tipo, tema=a.tema, comando=w["cmd"])
    try:
        t.agente({"op": "arrancar", "trabajos": c["trabajos"], "nombre": nombre, "ficha": ficha})
    except SinConexion as e:
        raise Fallo(f"se corto la conexion al arrancar ({e}). Antes de repetir, mira: remoto.py estado {nombre}")
    local = {"destino": destino or os.path.abspath(os.path.join(c["recibidos"], nombre)), "lanzado": empezo,
             "env": {k: os.environ[k] for k in ("GUI_SKILLS_CONFIG", "VEA_REMOTO_HOST", "VEA_REMOTO_SSH", "PATH") if k in os.environ}}
    os.makedirs(carpeta_local(), exist_ok=True)
    remoto_equipo.escribir_json(ficha_local(nombre), local)
    print(f"LANZADO {nombre}\n  sigue alla aunque se corte la conexion. Estado: python remoto.py estado {nombre}", flush=True)
    if a.sin_traer:
        print(f"  al terminar:  python remoto.py traer {nombre}")
        return 0
    if a.esperar:
        return esperar(c, nombre)
    try:
        arrancar_espera(nombre)
    except (remoto_equipo.Rechazo, OSError) as e:
        print(f"  AVISO: no se pudo dejar la espera en segundo plano ({e}). Al terminar: python remoto.py traer {nombre}")
        return 0
    print(f"  al terminar llega solo a: {local['destino']}\n  si no llega (laptop apagada): python remoto.py traer {nombre}")
    return 0


def arrancar_espera(nombre):
    """Proceso de este equipo, sin ventana y suelto de la terminal, que espera el trabajo y lo trae."""
    remoto_equipo.arrancar_desligado([sys.executable, os.path.abspath(__file__), "vigilar", ficha_local(nombre)], carpeta_local())


def vigilar(ficha):
    """Lo que corre ese proceso: el nombre del trabajo sale del nombre de la ficha y lo que dice queda en su .log."""
    nombre = os.path.splitext(os.path.basename(ficha))[0]
    local = remoto_equipo.leer_json(ficha)
    if not local:
        return 1
    os.environ.update(local.get("env", {}))
    with open(os.path.splitext(ficha)[0] + ".log", "a", encoding="utf-8", errors="replace") as log, \
            contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        try:
            return esperar(ajustes(), nombre)
        except (Fallo, SinConexion, OSError) as e:
            print(f"ERROR: {e}. Recuperalo con: python remoto.py traer {nombre}", flush=True)
            return 1


@contextlib.contextmanager
def cerrojo(nombre):
    """Da True si nadie mas espera este lanzamiento. El candado es del sistema: se suelta aunque el proceso muera."""
    os.makedirs(carpeta_local(), exist_ok=True)
    ruta = os.path.join(carpeta_local(), nombre + ".cerrojo")
    libre = False
    try:
        with open(ruta, "a+b") as f:            # al cerrar el archivo se suelta el candado
            f.seek(0)
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                libre = True
            except OSError:
                pass
            yield libre
    finally:
        if libre:
            with contextlib.suppress(OSError):
                os.remove(ruta)


def esperar(c, nombre):
    """Pregunta hasta que el trabajo acabe y lo trae. Siempre termina solo: tope total, demasiado rato sin conexion,
    fallo repetido, trabajo borrado alla u olvidado aqui. Solo hay una espera por lanzamiento."""
    lanzado = (remoto_equipo.leer_json(ficha_local(nombre)) or {}).get("lanzado")
    with cerrojo(f"{nombre}.{int((lanzado or 0) * 1000)}") as libre:
        if not libre:
            print(f"ya hay otra espera para {nombre}: esta termina", flush=True)
            return 1
        t, pausa, fallos, sin_red, fin = Transporte(c), PAUSA_S, 0, None, time.time() + ESPERA_MAX_S
        while True:
            actual = remoto_equipo.leer_json(ficha_local(nombre))
            if lanzado and (actual or {}).get("lanzado") != lanzado:
                print(f"{nombre} se borro o se lanzo otro con ese nombre: se deja de esperar", flush=True)
                return 1
            try:
                e = t.agente({"op": "estado", "trabajos": c["trabajos"], "nombre": nombre, "lineas": 0})
                if e["estado"] not in ("en_cola", "corriendo"):
                    return recibir(c, nombre, None, apartar=True)
                fallos, sin_red = 0, None
            except SinConexion as ex:
                sin_red = sin_red or time.time()
                if time.time() - sin_red >= SIN_CONEXION_MAX_S:
                    raise Fallo(f"{SIN_CONEXION_MAX_S / 60:.0f} min sin conexion: se deja de esperar. Luego: remoto.py traer {nombre}")
                print(f"sin conexion ({ex}); reintento", flush=True)
            except Fallo as ex:
                fallos += 1
                print(f"AVISO: {ex}", flush=True)
                if fallos >= 5 or str(ex).startswith(remoto_equipo.NO_EXISTE):
                    raise
            if time.time() >= fin:
                raise Fallo(f"{ESPERA_MAX_S / 3600:g} h sin terminar: se deja de esperar")
            time.sleep(pausa)
            pausa = min(pausa * 1.5, PAUSA_MAX_S)


def recibir(c, nombre, destino, apartar=False):
    """Trae salida/ a la carpeta de destino, comprobando tamano y sha256, sin sobrescribir.
    Con `apartar`, si alli ya hay algo distinto con ese nombre, usa <destino>-2, -3... en vez de rechazar."""
    t = Transporte(c)
    r = t.agente({"op": "archivos", "trabajos": c["trabajos"], "nombre": nombre}, 600)
    local = remoto_equipo.leer_json(ficha_local(nombre)) or {}
    destino = os.path.abspath(destino or local.get("destino") or os.path.join(c["recibidos"], nombre))
    alerta = r["estado"] == "alerta"            # hay resultado y se entrega, pero una persona debe revisarlo
    bien = r["estado"] == "terminado" or alerta
    salidas = [dict(f, destino=f["rel"][len("salida/"):]) for f in r["archivos"] if f["rel"].startswith("salida/")]
    if not bien:        # de un trabajo fallido solo sirve el registro, y no va a la carpeta de entregables
        salidas = []
        registro = [dict(f, destino=nombre + ".registro.log") for f in r["archivos"] if f["rel"] == "registro.log"]
        destino = carpeta_local()
    if bien and (not salidas or any(f["bytes"] <= 0 for f in salidas)):
        print(f"FALLO {nombre}: termino sin archivos utiles en salida/. Mira: python remoto.py estado {nombre}", flush=True)
        return 1
    for f in salidas:
        partes = f["destino"].split("/")
        if any(p in ("", ".", "..") or re.search(r'[\\:*?\[\]"<>|]', p) for p in partes):
            raise Fallo(f"nombre de salida que no se puede copiar: {f['rel']!r}")

    def chocan(carpeta):
        rutas = [(os.path.join(carpeta, *f["destino"].split("/")), f) for f in salidas]
        return [p for p, f in rutas if os.path.exists(p) and not (os.path.isfile(p) and remoto_equipo.huella(p) == f["sha256"])]

    if apartar:
        base, n = destino, 2
        while chocan(destino):
            destino, n = f"{base}-{n}", n + 1
    elif chocan(destino):
        raise Fallo("ya existen y son distintos, no se sobrescriben (usa otra carpeta con --destino):\n  " + "\n  ".join(chocan(destino)))
    llegaron, estaban = [], 0
    for f in salidas if bien else registro:
        final = os.path.join(destino, *f["destino"].split("/"))
        base_real = os.path.normcase(os.path.realpath(destino))
        if not os.path.normcase(os.path.realpath(final)).startswith(os.path.join(base_real, "")):          # vale entre discos
            raise Fallo("la ruta de salida atraviesa un enlace fuera del destino")
        if bien:
            llegaron.append(final)
            if os.path.exists(final):
                estaban += 1
                continue
        os.makedirs(os.path.dirname(final), exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".parte_", dir=os.path.dirname(final)) as tmp:
            parte = os.path.join(tmp, "parte")
            t.bajar(f"{r['ruta']}/{f['rel']}", parte)
            if os.path.getsize(parte) != f["bytes"] or remoto_equipo.huella(parte) != f["sha256"]:
                raise Fallo(f"{f['rel']} llego distinto: repite traer")
            if not bien:
                os.replace(parte, final)
                continue
            if os.path.exists(final):
                raise Fallo(f"{final} aparecio mientras se traia: no se sobrescribe")
            try:
                os.link(parte, final)  # creacion atomica: nunca sustituye un archivo que aparece durante la copia
            except FileExistsError:
                raise Fallo(f"{final} aparecio mientras se traia: no se sobrescribe")
            os.unlink(parte)
    if bien:
        t.agente({"op": "marcar_traido", "trabajos": c["trabajos"], "nombre": nombre,
                  "archivos": {f["rel"]: f["sha256"] for f in r["archivos"]}}, 600)
    if not bien:
        print(f"FALLO {nombre}: el trabajo NO termino bien ({r['estado']}). Registro: {os.path.join(destino, nombre + '.registro.log')}", flush=True)
        return 1
    if not salidas:
        print(f"FALLO {nombre}: termino sin archivos utiles en salida/. Mira: python remoto.py estado {nombre}", flush=True)
        return 1
    for p in llegaron if len(llegaron) <= 6 else [destino]:
        print(f"LLEGO: {p}")
    tiempos = []
    if r.get("inicio") and r.get("fin"):
        dura = datetime.datetime.fromisoformat(r["fin"]) - datetime.datetime.fromisoformat(r["inicio"])
        tiempos.append(f"computo alla {dura.total_seconds():.1f} s")
    if local.get("lanzado"):
        tiempos.append(f"total desde lanzar {time.time() - local['lanzado']:.0f} s")
    print(f"  {len(llegaron)} archivo(s), {sum(f['bytes'] for f in salidas) / 1e6:.2f} MB, tamano y sha256 comprobados"
          + (f" ({estaban} ya estaban)" if estaban else "") + ("; " + ", ".join(tiempos) if tiempos else ""), flush=True)
    if not alerta:
        return 0
    aviso = os.path.join(destino, voz.ARCHIVO_ALERTA)
    print(f"ALERTA {nombre}: los archivos llegaron, pero NO los entregues sin escucharlos. Detalle: {aviso}")
    with contextlib.suppress(OSError), open(aviso, encoding="utf-8", errors="replace") as f:
        print("".join("  | " + x for x in f.readlines()[:6]).rstrip(), flush=True)
    return voz.ALERTA_GUION


def estado(a, c):
    orden = {"op": "estado", "trabajos": c["trabajos"], "nombre": a.trabajo, "lineas": a.lineas}
    if a.dry_run:
        print(f"preguntaria a {c['host']} el estado de {a.trabajo or 'todos los trabajos'} en {c['trabajos']}")
        return 0
    r = Transporte(c).agente(orden)
    if not a.trabajo:
        for e in r["trabajos"]:
            print(f"{e['nombre']:<48} {e['tipo'] or '-':<7} {e['estado']}" + ("  (traido)" if e["traido"] else ""))
        if not r["trabajos"]:
            print("no hay trabajos en el equipo remoto")
        return 0
    print(f"{r['nombre']}: {r['estado']}" + (f" (codigo {r['codigo']})" if r.get("codigo") else "") + ("  (traido)" if r["traido"] else ""))
    print(f"  inicio {r.get('inicio', '-')}  fin {r.get('fin') or '-'}  carpeta {r['ruta']}")
    local = remoto_equipo.leer_json(ficha_local(a.trabajo))
    if local:
        print(f"  destino en este equipo: {local['destino']}")
    for linea in r["registro"]:
        print("  | " + linea)
    if r["estado"] == "alerta":
        print("  ALERTA: hay resultado, pero hay que escucharlo antes de entregar (salida/" + voz.ARCHIVO_ALERTA + ")")
        return voz.ALERTA_GUION
    return 0 if r["estado"] in ("en_cola", "corriendo", "terminado") else 1


def traer(a, c):
    if a.dry_run:
        local = remoto_equipo.leer_json(ficha_local(a.trabajo)) or {}
        destino = a.destino or local.get("destino") or os.path.join(c["recibidos"], a.trabajo)
        print(f"traeria salida/ de {c['trabajos']}/{a.trabajo} a {destino}, sin sobrescribir")
        return 0
    return recibir(c, a.trabajo, a.destino)


def limpiar(a, c):
    orden = {"op": "limpiar", "trabajos": c["trabajos"], "nombre": a.trabajo, "confirmado": a.si_borrar}
    if a.dry_run:
        print(f"{'borraria' if a.si_borrar else 'preguntaria por'} {c['trabajos']}/{a.trabajo} en {c['host']}")
        return 0
    r = Transporte(c).agente(orden)
    tam = f"{r['bytes'] / 1e6:.1f} MB"
    if r["borrado"]:
        with contextlib.suppress(OSError):
            os.remove(ficha_local(a.trabajo))          # una espera que siga viva lo nota y termina
        print(f"BORRADO en el equipo remoto: {r['ruta']} ({tam})")
        return 0
    print(f"NO se borro nada. Se borraria {r['ruta']} ({tam}). Para confirmarlo, repite con --si-borrar.")
    return 2


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    comun = argparse.ArgumentParser(add_help=False)
    comun.add_argument("--dry-run", action="store_true", help="dice que haria, sin conectarse")

    def nuevo(padre, nombre, **kw):
        return padre.add_parser(nombre, parents=[comun], **kw)

    p = nuevo(sub, "comprobar", help="esta activo el equipo remoto y que motores tiene")
    p.add_argument("--para", choices=["voz", "musica", "render"])
    p.add_argument("--voz")
    p.add_argument("--genero", choices=["mujer", "hombre"])
    p.add_argument("--motor", help="ace|claude (musica) o ffmpeg|mezclar|hyperframes|shotcut|effectcraft (render)")
    p.add_argument("--align", action="store_true")

    tipos = sub.add_parser("lanzar", help="manda un trabajo").add_subparsers(dest="tipo", required=True)
    v = nuevo(tipos, "voz")
    v.add_argument("guion")
    v.add_argument("--voz")
    v.add_argument("--genero", choices=["mujer", "hombre"])
    v.add_argument("--lang", default="es-419")
    v.add_argument("--align", action="store_true")
    m = nuevo(tipos, "musica")
    m.add_argument("--motor", required=True, choices=["ace", "claude"])
    m.add_argument("--prompt")
    m.add_argument("--backend", choices=["vulkan", "cpu"])
    m.add_argument("--pieza", choices=["calida", "tecnologia", "tranquila"])
    m.add_argument("--duracion", type=float)
    m.add_argument("--tempo", type=float)
    m.add_argument("--tono", type=int)
    m.add_argument("--cortes")
    r = nuevo(tipos, "render", epilog="despues de -- van los argumentos del motor, con rutas entrada/... y salida/...")
    r.add_argument("--motor", required=True, choices=["ffmpeg", "mezclar", "hyperframes", "shotcut", "effectcraft"])
    r.add_argument("--proyecto", help=".mlt (shotcut) o .ecproj (effectcraft); viaja con los archivos que usa")
    r.add_argument("--comp", help="composicion de EffectCraft (sin ella, la activa)")
    r.add_argument("--salida", help="nombre del video (por defecto, el del proyecto en .mp4)")
    r.add_argument("--entrada", action="append", default=[], help="archivo o carpeta que se sube a entrada/ (repetible)")
    for x in (v, m, r):
        x.add_argument("--tema", required=True, help="nombre corto: la carpeta sera AAAA-MM-DD-tema")
        x.add_argument("--destino", help="carpeta de este equipo a la que llega el resultado")
        modo = x.add_mutually_exclusive_group()
        modo.add_argument("--esperar", action="store_true", help="no devuelve hasta que llega el resultado")
        modo.add_argument("--sin-traer", action="store_true", help="no traerlo solo")
    for x in (v, m):
        x.add_argument("--seed", type=int)

    e = nuevo(sub, "estado", help="lista los trabajos o detalla uno")
    e.add_argument("trabajo", nargs="?")
    e.add_argument("--lineas", type=int, default=8)
    t = nuevo(sub, "traer", help="copia los resultados sin sobrescribir")
    t.add_argument("trabajo")
    t.add_argument("-o", "--destino", help="por defecto, el que se dio al lanzar")
    li = nuevo(sub, "limpiar", help="borra alla un trabajo ya traido")
    li.add_argument("trabajo")
    li.add_argument("--si-borrar", action="store_true", help="confirmacion explicita")
    return ap


def main(argv=None):
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(errors="replace")
        except Exception:
            pass
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["vigilar"] and len(argv) == 2:          # uso interno: el proceso que deja `lanzar`
        return vigilar(argv[1])
    resto = []
    if "--" in argv:
        i = argv.index("--")
        argv, resto = argv[:i], argv[i + 1:]
    a = build_parser().parse_args(argv)
    a.resto = resto
    c = ajustes()
    try:
        if a.cmd == "comprobar":
            return comprobar(a, c)
        if a.cmd == "lanzar":
            return lanzar(a, c)
        if sin_config(c):
            raise Fallo(f"no hay equipo remoto ({', '.join(sin_config(c))} sin definir)")
        return {"estado": estado, "traer": traer, "limpiar": limpiar}[a.cmd](a, c)
    except SinConexion as e:
        print(f"ERROR: el equipo remoto no responde ({e}). Lo ya lanzado sigue corriendo alla.", file=sys.stderr)
        return 3
    except Fallo as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
