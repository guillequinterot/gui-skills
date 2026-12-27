#!/usr/bin/env python
"""Manda voz, musica o render a otro equipo por SSH, lo deja corriendo alla y trae el resultado sin sobrescribir.

  python remoto.py comprobar [--para voz|musica|render] [--voz CLAVE|--genero G] [--motor M] [--align]
  python remoto.py lanzar voz guion.txt --tema intro [--voz CLAVE|--genero G] [--seed N] [--align]
  python remoto.py lanzar musica --tema intro --motor ace --prompt "instrumental calida" [--duracion 20] [--seed N]
  python remoto.py lanzar musica --tema intro --motor claude --pieza calida [--duracion 20]
  python remoto.py lanzar render --tema intro --motor ffmpeg --entrada "mi video.mp4" -- -i "entrada/mi video.mp4" salida/out.mp4
  python remoto.py lanzar render --tema intro --motor mezclar --entrada imagen.mp4 --entrada voz.wav -- --video entrada/imagen.mp4 --voz entrada/voz.wav -o salida/pieza.mp4
  python remoto.py estado [TRABAJO]
  python remoto.py traer TRABAJO -o CARPETA
  python remoto.py limpiar TRABAJO [--si-borrar]        # solo un trabajo ya traido; sin la bandera no borra nada
Todos admiten --dry-run (dice que haria, sin conectarse).

`comprobar` sale siempre con 0; la primera palabra dice que hacer: LISTO (va al equipo remoto) o, para hacerlo local,
FALTA, APAGADO, SIN_CONFIG, DESACTIVADO. Sin --para lista cada motor: LISTO o PARCIAL.

Ajustes en ~/.gui-skills/config.json (nunca en el repo):
  remoto_host          nombre o alias SSH del equipo (con llave: no se piden contrasenas)
  remoto_trabajos      carpeta absoluta de trabajos en ese equipo
  remoto_python        Python de ese equipo (por defecto `python`)
  remoto_ssh           ejecutable de ssh local (por defecto `ssh`; `remoto_scp`, el scp de la misma carpeta)
  remoto_activo        false lo desactiva (tambien la variable VEA_REMOTO=0)
  remoto_tiempo_limite segundos que puede tardar `comprobar` (por defecto 30; con el equipo apagado responde en unos 8)
Las rutas de los motores las lee el equipo remoto de SU config.json (ver remoto_equipo.py).
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _common import config_valor  # noqa: E402
import remoto_equipo  # noqa: E402
import voz  # noqa: E402


class SinConexion(Exception):
    pass


class Fallo(Exception):
    pass


def ajustes():
    ssh = config_valor("remoto_ssh", "VEA_REMOTO_SSH") or "ssh"
    carpeta, nombre = os.path.split(ssh)
    scp = config_valor("remoto_scp") or (os.path.join(carpeta, nombre.replace("ssh", "scp")) if carpeta else "scp")
    activo = os.environ.get("VEA_REMOTO", config_valor("remoto_activo"))
    return {"host": config_valor("remoto_host", "VEA_REMOTO_HOST"), "ssh": ssh, "scp": scp,
            "python": config_valor("remoto_python") or "python", "trabajos": (config_valor("remoto_trabajos") or "").rstrip("/\\"),
            "limite": float(config_valor("remoto_tiempo_limite") or 30),
            "activo": str(activo).strip().lower() not in ("0", "false", "no")}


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
                               capture_output=True, timeout=limite)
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
        r = subprocess.run([self.c["scp"], "-q", "-p"] + self.opciones() + args, capture_output=True, stdin=subprocess.DEVNULL)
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
    """Trabajo pedido -> (comando que correra alla, archivos de entrada/, requisitos, necesita los efectos)."""
    if a.tipo == "voz":
        v = voz.elegir(a.voz, a.genero)
        req = pedidos("voz", a.voz, a.genero, align=a.align)
        cmd = ["{python}", "scripts/voz.py", "entrada/" + os.path.basename(a.guion), "-o", "salida", "--voz", v["clave"], "--lang", a.lang]
        cmd += (["--seed", str(a.seed)] if a.seed is not None else []) + (["--align"] if a.align else [])
        return cmd, [a.guion], req, False
    if a.tipo == "musica":
        req = pedidos("musica", motor=a.motor)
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
        return cmd, [], req, False
    req = pedidos("render", motor=a.motor)
    if not a.resto:
        raise Fallo("faltan los argumentos del motor despues de -- (rutas relativas: entrada/... y salida/...)")
    inicio = {"ffmpeg": ["{programa:ffmpeg}", "-nostdin", "-n"], "mezclar": ["{python:numpy}", "scripts/mezclar.py"],
              "hyperframes": ["{programa:hyperframes}"]}[a.motor]
    return inicio + a.resto, a.entrada, req, a.motor == "mezclar"


def revisar_entradas(entradas):
    vistos = {}
    for p in entradas:
        if not os.path.exists(p):
            raise Fallo(f"no existe la entrada: {p}")
        n = os.path.basename(os.path.abspath(p))
        if not n or n.lower() in vistos:
            raise Fallo(f"dos entradas se llamarian igual alla: {n!r}")
        vistos[n.lower()] = p


def empaquetar(destino, con_efectos):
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
    return ruta


def lanzar(a, c):
    if not c["activo"]:
        raise Fallo("el equipo remoto esta desactivado: hazlo en este equipo")
    if sin_config(c):
        raise Fallo(f"no hay equipo remoto ({', '.join(sin_config(c))} sin definir): hazlo en este equipo")
    if not resumir(a.tema):
        raise Fallo("--tema necesita letras o numeros")
    cmd, entradas, req, con_efectos = preparar(a)
    revisar_entradas(entradas)
    nombre = f"{datetime.date.today().isoformat()}-{resumir(a.tema)}"
    if a.dry_run:
        print(f"trabajo: {c['host']}:{c['trabajos']}/{nombre}")
        for p in entradas:
            print(f"  sube  {p} -> entrada/{os.path.basename(os.path.abspath(p))}")
        print("  sube  paquete.zip (scripts/" + (" y assets/sfx-cc0/" if con_efectos else "") + ")")
        print("  corre " + subprocess.list2cmdline(cmd))
        return 0
    t = Transporte(c)
    hecho = t.agente({"op": "crear", "trabajos": c["trabajos"], "nombre": nombre, "motores": req})
    if "faltan" in hecho:
        faltan = " | ".join(f"{k}: {'; '.join(v)}" for k, v in hecho["faltan"].items())
        raise Fallo(f"el equipo remoto no tiene lo necesario ({faltan}): hazlo en este equipo")
    nombre, ruta = hecho["nombre"], hecho["ruta"]
    try:
        with tempfile.TemporaryDirectory(prefix="remoto_") as tmp:
            t.subir([empaquetar(tmp, con_efectos)], ruta)
        if entradas:
            t.subir([os.path.abspath(p) for p in entradas], ruta + "/entrada")
    except (Fallo, OSError, KeyboardInterrupt):
        try:
            t.agente({"op": "descartar", "trabajos": c["trabajos"], "nombre": nombre})
        except (Fallo, SinConexion):
            print(f"AVISO: quedo a medias la carpeta {ruta}; borrala a mano.")
        raise
    ficha = {"tipo": a.tipo, "tema": a.tema, "comando": cmd}
    try:
        t.agente({"op": "arrancar", "trabajos": c["trabajos"], "nombre": nombre, "ficha": ficha})
    except SinConexion as e:
        raise Fallo(f"se corto la conexion al arrancar ({e}). Antes de repetir, mira: remoto.py estado {nombre}")
    print(f"LANZADO {nombre}\n  sigue alla aunque se corte la conexion. Estado: python remoto.py estado {nombre}\n"
          f"  al terminar:  python remoto.py traer {nombre} -o <carpeta>")
    return 0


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
    for linea in r["registro"]:
        print("  | " + linea)
    return 0 if r["estado"] in ("en_cola", "corriendo", "terminado") else 1


def traer(a, c):
    if a.dry_run:
        print(f"traeria salida/ y registro.log de {c['trabajos']}/{a.trabajo} a {os.path.join(a.out, a.trabajo)}, sin sobrescribir")
        return 0
    t = Transporte(c)
    r = t.agente({"op": "archivos", "trabajos": c["trabajos"], "nombre": a.trabajo}, 600)
    destino = os.path.join(a.out, a.trabajo)
    pendientes, chocan = [], []
    for f in r["archivos"]:
        partes = f["rel"].split("/")
        if any(p in ("", ".", "..") or re.search(r'[\\:*?\[\]"<>|]', p) for p in partes):
            raise Fallo(f"nombre de salida que no se puede copiar: {f['rel']!r}")
        local = os.path.join(destino, *partes)
        if not os.path.exists(local):
            pendientes.append((f, local))
        elif not (os.path.isfile(local) and remoto_equipo.huella(local) == f["sha256"]):
            chocan.append(local)
    if chocan:
        raise Fallo("ya existen y son distintos, no se sobrescriben (usa otra carpeta con -o):\n  " + "\n  ".join(chocan))
    for f, local in pendientes:
        os.makedirs(os.path.dirname(local), exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".parte_", dir=os.path.dirname(local)) as tmp:
            parte = os.path.join(tmp, "parte")
            t.bajar(f"{r['ruta']}/{f['rel']}", parte)
            if remoto_equipo.huella(parte) != f["sha256"]:
                raise Fallo(f"{f['rel']} llego distinto: repite traer")
            if os.path.exists(local):
                raise Fallo(f"{local} aparecio mientras se traia: no se sobrescribe")
            os.rename(parte, local)
    t.agente({"op": "marcar_traido", "trabajos": c["trabajos"], "nombre": a.trabajo,
              "archivos": {f["rel"]: f["sha256"] for f in r["archivos"]}}, 600)
    salidas = [f for f in r["archivos"] if f["rel"].startswith("salida/")]
    print(f"{'TRAIDO' if r['estado'] == 'terminado' else 'TRAIDO (el trabajo NO termino bien: ' + r['estado'] + ')'}: "
          f"{len(salidas)} archivo(s) de salida y el registro en {destino}"
          + (f" ({len(r['archivos']) - len(pendientes)} ya estaban)" if len(pendientes) < len(r["archivos"]) else ""))
    return 0 if r["estado"] == "terminado" and salidas else 1


def limpiar(a, c):
    orden = {"op": "limpiar", "trabajos": c["trabajos"], "nombre": a.trabajo, "confirmado": a.si_borrar}
    if a.dry_run:
        print(f"{'borraria' if a.si_borrar else 'preguntaria por'} {c['trabajos']}/{a.trabajo} en {c['host']}")
        return 0
    r = Transporte(c).agente(orden)
    tam = f"{r['bytes'] / 1e6:.1f} MB"
    if r["borrado"]:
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
    p.add_argument("--motor", help="ace|claude (musica) o ffmpeg|mezclar|hyperframes (render)")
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
    r.add_argument("--motor", required=True, choices=["ffmpeg", "mezclar", "hyperframes"])
    r.add_argument("--entrada", action="append", default=[], help="archivo o carpeta que se sube a entrada/ (repetible)")
    for x in (v, m, r):
        x.add_argument("--tema", required=True, help="nombre corto: la carpeta sera AAAA-MM-DD-tema")
    for x in (v, m):
        x.add_argument("--seed", type=int)

    e = nuevo(sub, "estado", help="lista los trabajos o detalla uno")
    e.add_argument("trabajo", nargs="?")
    e.add_argument("--lineas", type=int, default=8)
    t = nuevo(sub, "traer", help="copia los resultados sin sobrescribir")
    t.add_argument("trabajo")
    t.add_argument("-o", "--out", required=True)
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
