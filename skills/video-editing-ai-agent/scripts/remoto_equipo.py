#!/usr/bin/env python
"""Lado del equipo remoto de remoto.py. ASCII a proposito: viaja por la entrada estandar de `python -`.

Dos usos:
  - atender(orden): lo que pide remoto.py (comprobar, crear, arrancar, estado, archivos, marcar_traido, descartar, limpiar);
  - python remoto_equipo.py <carpeta-del-trabajo>: corre el trabajo. Lo arranca `arrancar`, desligado de la sesion SSH.
Las rutas de los motores salen del ~/.gui-skills/config.json de ESE equipo (mismas claves que en el que pide), mas
`kokoro_dir`, `ffmpeg`, `node`, `hyperframes`, `melt` y `effectcraft_cli` (opcionales: sin ellas se usa
~/.gui-skills/kokoro, el PATH y la carpeta `programas` que este al lado de la de trabajos).
Nada de lo que se arranca aqui muestra ventana.
"""
import base64
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

MARCA = "@@REMOTO@@"
PAQUETE = "paquete.zip"
FICHA, ESTADO, REGISTRO, TRAIDO = "trabajo.json", "estado.json", "registro.log", "traido.json"
NOMBRE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]{0,80}\Z")
PROGRAMAS = ("ffmpeg", "node", "hyperframes", "melt", "effectcraft-cli")
CLAVES = {"effectcraft-cli": "effectcraft_cli"}          # nombre del programa -> clave de config, si difieren
EN_PROGRAMAS = {"melt": "shotcut/Shotcut/melt.exe", "effectcraft-cli": "effectcraft/*/effectcraft-cli.exe",
                "hyperframes": "hyperframes/hyperframes.cmd"}
SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)          # Windows: que ningun proceso abra consola
ESPERA_ARRANQUE_S = 120
NO_EXISTE = "no existe el trabajo "
CMD_PELIGROSOS = frozenset('&|<>^%"!\r\n')          # cmd.exe (todo .cmd o .bat) los toma como ordenes


class Rechazo(Exception):
    pass


def leer_config():
    ruta = os.environ.get("GUI_SKILLS_CONFIG") or os.path.join(os.path.expanduser("~"), ".gui-skills", "config.json")
    try:
        with open(ruta, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def dir_kokoro(cfg):
    return os.environ.get("VEA_KOKORO_DIR") or cfg.get("kokoro_dir") or os.path.join(os.path.expanduser("~"), ".gui-skills", "kokoro")


def programa(cfg, nombre):
    ruta = cfg.get(CLAVES.get(nombre, nombre))
    if ruta:
        return ruta if os.path.isfile(ruta) else None
    ruta = shutil.which(nombre)
    if ruta or nombre not in EN_PROGRAMAS or not cfg.get("_programas"):
        return ruta
    hallados = glob.glob(os.path.join(glob.escape(cfg["_programas"]), *EN_PROGRAMAS[nombre].split("/")))
    version = lambda p: [(int(x), "") if x.isdigit() else (-1, x) for x in re.split(r"(\d+)", p)]          # 0.27 va despues de 0.9
    return max(hallados, key=version) if hallados else None


def con_programas(cfg, trabajos):
    """La config mas la carpeta `programas` hermana de la de trabajos."""
    return dict(cfg, _programas=os.path.join(os.path.dirname(os.path.abspath(trabajos)), "programas")) if trabajos else cfg


def python_con(cfg, modulos):
    """Primer Python (el propio o el del entorno de Kokoro) que tiene todos esos modulos, o None."""
    venv = os.path.join(dir_kokoro(cfg), "venv")
    propio = re.sub(r"(?i)pythonw(\.exe)?\Z", r"python\1", sys.executable)        # el que corre desligado es pythonw
    for py in (propio, os.path.join(venv, "Scripts", "python.exe"), os.path.join(venv, "bin", "python")):
        if not os.path.isfile(py):
            continue
        if not modulos:
            return py
        codigo = "import importlib.util as u,sys; sys.exit(any(u.find_spec(m) is None for m in sys.argv[1:]))"
        if subprocess.run([py, "-c", codigo] + list(modulos), capture_output=True, stdin=subprocess.DEVNULL,
                          creationflags=SIN_VENTANA).returncode == 0:
            return py
    return None


def falta(cfg, requisito):
    """None si el requisito se cumple; si no, que falta."""
    tipo, valor = requisito
    if tipo == "config":
        ruta = cfg.get(valor)
        if not ruta:
            return "%s (sin configurar)" % valor
        return None if os.path.exists(ruta) else "%s (no existe: %s)" % (valor, ruta)
    if tipo == "kokoro":
        ruta = os.path.join(dir_kokoro(cfg), *valor.split("/"))
        return None if os.path.exists(ruta) else "Kokoro (no existe: %s)" % ruta
    if tipo == "programa":
        return None if programa(cfg, valor) else "%s (no esta)" % valor
    if tipo == "modulos":
        return None if python_con(cfg, valor) else "Python con %s" % " y ".join(valor)
    return "requisito desconocido: %s" % tipo


# ---------------- trabajos

def raiz_trabajos(trabajos):
    if not trabajos or not os.path.isabs(trabajos):
        raise Rechazo("la carpeta de trabajos debe ser una ruta absoluta")
    raiz = os.path.realpath(trabajos)
    padre = os.path.dirname(raiz)
    if padre == raiz or os.path.dirname(padre) == padre:
        raise Rechazo("la carpeta de trabajos no puede ser la raiz de un disco ni colgar directamente de ella: " + raiz)
    return raiz


def es_enlace(ruta):
    """Enlace simbolico o junction de Windows."""
    try:
        atributos = getattr(os.lstat(ruta), "st_file_attributes", 0)
    except OSError:
        return False
    return os.path.islink(ruta) or bool(atributos & 0x400)


def carpeta(trabajos, nombre):
    """Carpeta de un trabajo, comprobando que este de verdad dentro de la carpeta de trabajos."""
    if not NOMBRE.match(nombre or ""):
        raise Rechazo("nombre de trabajo no valido: %r" % nombre)
    raiz = raiz_trabajos(trabajos)
    ruta = os.path.join(raiz, nombre)
    if not os.path.isdir(ruta):
        raise Rechazo(NO_EXISTE + nombre)
    if es_enlace(ruta) or os.path.normcase(os.path.dirname(os.path.realpath(ruta))) != os.path.normcase(raiz):
        raise Rechazo("el trabajo %s es un enlace hacia otro sitio: no se toca" % nombre)
    return ruta


def tamano(ruta):
    """Bytes que hay dentro de ruta, sin entrar en ningun enlace (os.walk si entra en las junctions)."""
    if es_enlace(ruta):
        return 0
    if os.path.isdir(ruta):
        return sum(tamano(os.path.join(ruta, n)) for n in os.listdir(ruta))
    return os.path.getsize(ruta)


def borrar_arbol(ruta, ignorar=False):
    """Borra ruta. De un enlace o junction se quita el enlace: lo que hay al otro lado no se toca."""
    try:
        if es_enlace(ruta):
            try:
                os.unlink(ruta)
            except OSError:
                os.rmdir(ruta)
            return
        if not os.path.isdir(ruta):
            os.remove(ruta)
            return
        for n in os.listdir(ruta):
            borrar_arbol(os.path.join(ruta, n), ignorar)
        os.rmdir(ruta)
    except OSError:
        if not ignorar:
            raise


def desempaquetar(ruta):
    """El zip con los scripts que viaja con el trabajo (una sola copia en vez de decenas)."""
    zip_ruta = os.path.join(ruta, PAQUETE)
    if not os.path.isfile(zip_ruta):
        raise Rechazo("no llego el paquete de scripts")
    with zipfile.ZipFile(zip_ruta) as z:
        z.extractall(ruta)          # zipfile descarta rutas absolutas y ".."
    os.remove(zip_ruta)


def leer_json(ruta):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def escribir_json(ruta, datos):
    with open(ruta + ".tmp", "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=1)
    os.replace(ruta + ".tmp", ruta)


def ahora():
    return datetime.datetime.now().isoformat(timespec="milliseconds")


def marca_de_proceso(pid):
    """Momento de creacion del proceso si sigue vivo (distingue un PID reutilizado), o None."""
    if os.name != "nt":
        try:
            os.kill(pid, 0)
        except OSError:
            return None
        return 1
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.restype = wintypes.HANDLE
    k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return None
    try:
        codigo = wintypes.DWORD()
        if not k.GetExitCodeProcess(h, ctypes.byref(codigo)) or codigo.value != 259:
            return None
        t = [wintypes.FILETIME() for _ in range(4)]
        if not k.GetProcessTimes(h, *[ctypes.byref(x) for x in t]):
            return 1
        return (t[0].dwHighDateTime << 32) | t[0].dwLowDateTime
    finally:
        k.CloseHandle(h)


def estado_de(ruta):
    e = leer_json(os.path.join(ruta, ESTADO)) or {"estado": "sin_arrancar"}
    if e["estado"] == "corriendo" and marca_de_proceso(e.get("pid", 0)) != e.get("marca"):
        # pudo terminar entre la lectura y la comprobacion
        e = leer_json(os.path.join(ruta, ESTADO)) or e
        if e["estado"] == "corriendo":
            e["estado"] = "interrumpido"
    if e["estado"] == "en_cola":
        creado = e.get("creado")
        if creado and (datetime.datetime.now() - datetime.datetime.fromisoformat(creado)).total_seconds() > ESPERA_ARRANQUE_S:
            e["estado"] = "no_arranco"
    ficha = leer_json(os.path.join(ruta, FICHA)) or {}
    e.update(nombre=os.path.basename(ruta), tipo=ficha.get("tipo"), traido=os.path.exists(os.path.join(ruta, TRAIDO)))
    return e


def cola_del_registro(ruta, lineas):
    try:
        with open(os.path.join(ruta, REGISTRO), "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - 20000))
            texto = f.read().decode("utf-8", "replace")
    except OSError:
        return []
    return [x for x in texto.replace("\r", "\n").split("\n") if x.strip()][-lineas:] if lineas > 0 else []


def huella(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(1 << 20), b""):
            h.update(trozo)
    return h.hexdigest()


def resultados(ruta):
    """Archivos de salida/ (sin las carpetas cache ni las ocultas) y el registro, con tamano y huella."""
    lista = []
    for propio in (os.path.join(ruta, "salida"), os.path.join(ruta, REGISTRO)):
        if es_enlace(propio):
            raise Rechazo("la salida contiene un enlace: " + propio)
    for base, dirs, archivos in os.walk(os.path.join(ruta, "salida")):
        dirs[:] = [d for d in dirs if d != "cache" and not d.startswith(".")]
        for d in dirs:
            if es_enlace(os.path.join(base, d)):
                raise Rechazo("la salida contiene un enlace: " + os.path.join(base, d))
        for a in archivos:
            p = os.path.join(base, a)
            if es_enlace(p):
                raise Rechazo("la salida contiene un enlace: " + p)
            lista.append(p)
    if os.path.isfile(os.path.join(ruta, REGISTRO)):
        lista.append(os.path.join(ruta, REGISTRO))
    return [{"rel": os.path.relpath(p, ruta).replace(os.sep, "/"), "bytes": os.path.getsize(p), "sha256": huella(p)} for p in sorted(lista)]


# ---------------- arranque y ejecucion

def sin_consola(python):
    """pythonw.exe, si esta junto a ese python: un proceso sin consola no puede mostrar ninguna."""
    w = os.path.join(os.path.dirname(python), "pythonw.exe")
    return w if os.path.basename(python).lower() == "python.exe" and os.path.isfile(w) else python


def arrancar_desligado(cmd, cwd):
    """En Windows, OpenSSH mata los hijos al cerrar la sesion: el proceso se crea por WMI, fuera de ella.
    Va con la ventana oculta (ShowWindow=0) y, si es Python, con pythonw."""
    if os.name != "nt":
        return subprocess.Popen(cmd, cwd=cwd, start_new_session=True, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).pid
    q = lambda s: "'" + re.sub("(['\u2018\u2019\u201a\u201b])", r"\1\1", s) + "'"          # PowerShell cierra tambien con las curvas
    cmd = [sin_consola(cmd[0])] + list(cmd[1:])
    ps = ("$ProgressPreference='SilentlyContinue';"
          "$s=New-CimInstance -CimClass (Get-CimClass Win32_ProcessStartup) -ClientOnly -Property @{ShowWindow=[uint16]0};"
          "$r=Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine=%s;CurrentDirectory=%s;"
          "ProcessStartupInformation=$s};"
          "Write-Output ('RV={0} PID={1}' -f $r.ReturnValue,$r.ProcessId)") % (q(subprocess.list2cmdline(cmd)), q(cwd))
    b64 = base64.b64encode(ps.encode("utf-16le")).decode("ascii")
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden", "-EncodedCommand", b64],
                       capture_output=True, stdin=subprocess.DEVNULL, creationflags=SIN_VENTANA)
    m = re.search(rb"RV=(\d+) PID=(\d+)", r.stdout)
    if not m or m.group(1) != b"0":
        raise Rechazo("Windows no dejo crear el proceso: " + (r.stdout + r.stderr).decode("ascii", "replace")[-300:])
    return int(m.group(2))


def resolver(cfg, token):
    """{python}, {python:numpy,soundfile} o {programa:ffmpeg} -> ruta en este equipo."""
    m = re.match(r"^\{(python|programa)(?::([\w,-]+))?\}\Z", token)
    if not m:
        return token
    if m.group(1) == "python":
        ruta = python_con(cfg, [x for x in (m.group(2) or "").split(",") if x])
    else:
        ruta = programa(cfg, m.group(2))
    if not ruta:
        raise Rechazo("en este equipo falta " + token)
    return ruta


def entorno(cfg, path_inicial, temporal=None):
    propios = [os.path.dirname(cfg[c]) for c in (CLAVES.get(p, p) for p in PROGRAMAS) if cfg.get(c) and os.path.isfile(cfg[c])]
    env = dict(os.environ, PATH=os.pathsep.join(propios + [path_inicial or os.environ.get("PATH", "")]),
               VEA_KOKORO_DIR=dir_kokoro(cfg), PYTHONUTF8="1", PYTHONUNBUFFERED="1",
               HYPERFRAMES_RENDER_DETACHED="1")   # el padre (WMI) se cierra: sin esto HyperFrames cancela el render
    if temporal:       # los temporales y caches del trabajo quedan dentro de su carpeta
        env.update(TEMP=temporal, TMP=temporal, LOCALAPPDATA=temporal)
    return env


def correr(ruta):
    ficha = leer_json(os.path.join(ruta, FICHA))
    estado = {"estado": "corriendo", "pid": os.getpid(), "marca": marca_de_proceso(os.getpid()), "inicio": ahora()}
    escribir_json(os.path.join(ruta, ESTADO), estado)
    if os.name == "nt":        # que el equipo no se suspenda a mitad de un trabajo largo
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    codigo, error = 1, None
    temporal = os.path.join(ruta, "tmp")
    with open(os.path.join(ruta, REGISTRO), "ab") as log:
        try:
            cfg = con_programas(leer_config(), os.path.dirname(ruta))
            os.makedirs(temporal, exist_ok=True)
            env = entorno(cfg, ficha.get("path"), temporal)
            os.environ["PATH"] = env["PATH"]        # el proceso desligado nace con otro PATH: se busca con el de la sesion
            cmd = [resolver(cfg, ficha["comando"][0])] + ficha["comando"][1:]
            if cmd[0].lower().endswith((".cmd", ".bat")):
                malos = [x for x in cmd[1:] if CMD_PELIGROSOS & set(x)]
                if malos:
                    raise Rechazo("no se ejecuta: %s arranca por cmd.exe y este argumento se leeria como orden: %r"
                                  % (os.path.basename(cmd[0]), malos[0]))
            donde = os.path.join(ruta, "entrada") if ficha.get("cwd") == "entrada" else ruta
            log.write(("> " + subprocess.list2cmdline(cmd) + "\n").encode("utf-8"))
            log.flush()
            codigo = subprocess.run(cmd, cwd=donde, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                    creationflags=SIN_VENTANA).returncode
            salida = ficha.get("salida")          # algunos motores salen con 0 sin haber escrito nada
            if codigo == 0 and salida:
                final = os.path.join(ruta, *salida.split("/"))
                if not os.path.isfile(final) or not os.path.getsize(final):
                    codigo, error = 1, "el motor termino sin generar " + salida
                    log.write((error + "\n").encode("utf-8"))
        except Exception as e:  # noqa
            error = "%s: %s" % (type(e).__name__, e)
            log.write((error + "\n").encode("utf-8", "replace"))
    borrar_arbol(temporal, ignorar=True)
    final = "terminado" if codigo == 0 else "fallo"
    alerta = ficha.get("alerta")          # codigo con el que un motor dice "hay resultado, pero revisalo"
    if alerta and codigo == alerta["codigo"] and not error:
        exige = [os.path.join(ruta, *x.split("/")) for x in alerta["exige"]]
        if all(os.path.isfile(x) and os.path.getsize(x) for x in exige):
            final = "alerta"
    estado.update(estado=final, codigo=codigo, fin=ahora(), error=error)
    escribir_json(os.path.join(ruta, ESTADO), estado)
    return codigo


# ---------------- ordenes

def atender(orden, cfg=None, arrancar=arrancar_desligado):
    cfg = leer_config() if cfg is None else cfg
    op, trabajos = orden["op"], orden.get("trabajos")

    if op == "comprobar":
        cfg = con_programas(cfg, trabajos)
        motores = {nombre: [x for x in (falta(cfg, r) for r in reqs) if x] for nombre, reqs in orden["motores"].items()}
        return {"motores": motores, "trabajos_existe": bool(trabajos) and os.path.isdir(trabajos)}

    if op == "crear":
        faltan = atender(dict(orden, op="comprobar", motores=orden.get("motores", {})), cfg)["motores"]
        faltan = {k: v for k, v in faltan.items() if v}
        if faltan:
            return {"faltan": faltan}
        raiz = raiz_trabajos(trabajos)
        if not NOMBRE.match(orden["nombre"]):
            raise Rechazo("nombre de trabajo no valido: %r" % orden["nombre"])
        os.makedirs(raiz, exist_ok=True)
        for n in range(1, 100):
            nombre = orden["nombre"] if n == 1 else "%s-%d" % (orden["nombre"], n)
            ruta = os.path.join(raiz, nombre)
            try:
                os.mkdir(ruta)
            except FileExistsError:
                continue
            os.mkdir(os.path.join(ruta, "entrada"))
            os.mkdir(os.path.join(ruta, "salida"))
            return {"nombre": nombre, "ruta": ruta.replace(os.sep, "/")}
        raise Rechazo("demasiados trabajos con el nombre " + orden["nombre"])

    if op == "estado" and not orden.get("nombre"):
        raiz = raiz_trabajos(trabajos)
        nombres = sorted(n for n in os.listdir(raiz) if NOMBRE.match(n) and os.path.isfile(os.path.join(raiz, n, FICHA))) if os.path.isdir(raiz) else []
        return {"trabajos": [estado_de(os.path.join(raiz, n)) for n in nombres]}

    ruta = carpeta(trabajos, orden.get("nombre"))

    if op == "arrancar":
        ficha = dict(orden["ficha"], path=os.environ.get("PATH", ""), creado=ahora())
        if os.path.exists(os.path.join(ruta, FICHA)):
            raise Rechazo("ese trabajo ya se lanzo")
        desempaquetar(ruta)
        escribir_json(os.path.join(ruta, FICHA), ficha)
        escribir_json(os.path.join(ruta, ESTADO), {"estado": "en_cola", "creado": ficha["creado"]})
        arrancar([sys.executable, os.path.join(ruta, "scripts", "remoto_equipo.py"), ruta], ruta)
        return {"nombre": os.path.basename(ruta)}

    if op == "descartar":      # solo un trabajo que no llego a lanzarse (fallo la subida)
        if os.path.exists(os.path.join(ruta, FICHA)):
            raise Rechazo("ese trabajo ya se lanzo: usa limpiar")
        borrar_arbol(ruta)
        return {"borrado": True}

    if not os.path.isfile(os.path.join(ruta, FICHA)):
        raise Rechazo("esa carpeta no es un trabajo de remoto.py (no tiene %s)" % FICHA)
    estado = estado_de(ruta)

    if op == "estado":
        return dict(estado, ruta=ruta.replace(os.sep, "/"), registro=cola_del_registro(ruta, orden.get("lineas", 8)))

    if estado["estado"] in ("en_cola", "corriendo"):
        raise Rechazo("el trabajo sigue %s" % estado["estado"].replace("_", " "))

    if op == "archivos":
        return {"estado": estado["estado"], "ruta": ruta.replace(os.sep, "/"), "archivos": resultados(ruta),
                "inicio": estado.get("inicio"), "fin": estado.get("fin")}

    if op == "marcar_traido":
        reales = {a["rel"]: a["sha256"] for a in resultados(ruta)}
        if orden["archivos"] != reales:
            raise Rechazo("los resultados cambiaron mientras se traian: repite traer")
        escribir_json(os.path.join(ruta, TRAIDO), {"fecha": ahora(), "archivos": reales})
        return {"marcado": True}

    if op == "limpiar":
        if not estado["traido"]:
            raise Rechazo("ese trabajo no se ha traido todavia: primero `traer`")
        ocupa = tamano(ruta)
        if orden.get("confirmado") is not True:
            return {"borrado": False, "ruta": ruta.replace(os.sep, "/"), "bytes": ocupa}
        borrar_arbol(ruta)
        return {"borrado": True, "ruta": ruta.replace(os.sep, "/"), "bytes": ocupa}

    raise Rechazo("orden desconocida: " + op)


def responder(texto, **kw):
    """Punto de entrada del programa que manda remoto.py: la respuesta va en una linea marcada y en ASCII."""
    try:
        r = dict(atender(json.loads(texto), **kw), ok=True)
    except Rechazo as e:
        r = {"ok": False, "error": str(e)}
    except Exception as e:  # noqa
        r = {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}
    print(MARCA + json.dumps(r))


if __name__ == "__main__" and len(sys.argv) > 1:
    sys.exit(correr(sys.argv[1]))
