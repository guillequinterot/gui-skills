#!/usr/bin/env python
"""Revisa lo que va despues de `--` en `remoto.py lanzar render` ANTES de enviar nada.

Evita descuidos: una ruta que pise algo fuera de la carpeta del trabajo, u opciones del motor que escriban donde
no toca. NO es una frontera de seguridad (quien lanza ya tiene SSH en ese equipo): no resiste a quien disfrace la
ruta a proposito ni revisa lo que haya dentro de un proyecto o de un archivo de entrada.
"""
import re

from remoto_equipo import CMD_PELIGROSOS

# tras estos caracteres un motor puede empezar a leer una ruta: opcion=valor, protocolo:ruta, tee a|[f=x]b, comillas, grafo
_SEPARADORES = "=:|\\[\\];,'\""
# raiz (/ o \, tambien \\equipo y las URLs), unidad con barra, o unidad sin barra al principio (C:video.mp4)
_ABSOLUTA = re.compile(r"(?:^|[%s])\s*[\\/]|(?<![A-Za-z0-9_])[A-Za-z]:[\\/]|^[A-Za-z]:" % _SEPARADORES)
_TROZOS = re.compile(r"[\\/%s]" % _SEPARADORES)
# los filtros de ffmpeg se escriben C\\:/x: se quita el escape antes de mirar
_ESCAPE = re.compile(r"\\+(?=[:'\",;\[\]=|])")

FFMPEG_PROHIBIDAS = ("-filter_script", "-filter_complex_script", "-dump_attachment")
# propiedades de `melt` que cambian a donde se escribe o que se carga
MELT_PROHIBIDAS = ("target", "resource", "mlt_service")
# opciones de `effectcraft-cli render` que no escriben en otra parte (quedan fuera --out, --project, --queue, --template...)
EFFECTCRAFT_PERMITIDAS = frozenset(
    "--" + o for o in ("format start end work-area fps resolution quality channels jpeg-quality bitrate prores audio profile level "
                       "rate-control video-quality keyint webm-codec audio-bitrate opus-app exr-compression exr-depth "
                       "allow-missing allow-missing-effects").split())


def sale_del_trabajo(texto):
    s = _ESCAPE.sub("", texto)
    return bool(_ABSOLUTA.search(s)) or any(t.strip() == ".." for t in _TROZOS.split(s))


def revisar(motor, args):
    """None si los argumentos se pueden enviar; si no, que pasa y que hacer."""
    for a in args:
        pegado = a[2:] if motor in ("mezclar", "hyperframes") and a.startswith("-o") else ""       # -oC:\x.mp4
        if sale_del_trabajo(a) or (pegado and sale_del_trabajo(pegado)):
            return (f"no se envia {a!r}: nada de rutas absolutas, con unidad, de red, URLs ni '..'. Usa rutas relativas "
                    "entrada/... y salida/...; lo que haga falta (tambien una fuente de letra) subelo con --entrada, "
                    "y un texto de pantalla con URL ponlo en un archivo (textfile=entrada/texto.txt)")
    if motor == "ffmpeg":
        for a in args:
            if a.split(":")[0] in FFMPEG_PROHIBIDAS or a.startswith("-/"):
                return (f"no se envia {a!r}: saca opciones o nombres de archivo de otro sitio y aqui no se pueden revisar. "
                        "Escribe los filtros directamente en -vf o -filter_complex")
    elif motor == "shotcut":
        for a in args:
            m = re.match(r"([A-Za-z_][\w.-]*)=", a)
            if not m or m.group(1).lower() in MELT_PROHIBIDAS:
                return (f"no se envia {a!r}: despues de -- van solo propiedades de la salida (crf=20, s=1280x720), "
                        "no opciones de melt ni target/resource. El nombre del video se pone con --salida")
    elif motor == "effectcraft":
        for a in args:
            if a.startswith("-") and a.split("=")[0] not in EFFECTCRAFT_PERMITIDAS:
                return (f"no se envia {a!r}: opcion de EffectCraft no admitida. Valen: {' '.join(sorted(EFFECTCRAFT_PERMITIDAS))}. "
                        "La salida se pone con --salida y la composicion con --comp")
        for antes, a in zip([""] + args, args):
            if not a.startswith("-") and not antes.startswith("--"):
                return f"no se envia {a!r}: suelto no es una opcion de `effectcraft-cli render`"
    elif motor == "hyperframes":
        if args[:1] != ["render"]:
            return ("hyperframes remoto solo admite `render` (init, add, upgrade, skills... escriben fuera del trabajo): "
                    "-- render <carpeta en entrada/> -o salida/video.mp4")
        lote = any(a.split("=")[0] == "--batch" for a in args)          # HyperFrames mete los datos en la ruta sin limpiarlos
        if lote and any(re.search(r"\{(?!index\})", a) for a in args):
            return ("con --batch el nombre de salida solo admite {index} (-o salida/v-{index}.mp4): los demas marcadores "
                    "salen del archivo de filas y pueden sacar el video de la carpeta")
        for a in args:
            if CMD_PELIGROSOS & set(a):
                return (f"no se envia {a!r}: HyperFrames arranca por un .cmd y cmd.exe tomaria & | < > ^ % \" ! como ordenes. "
                        "Cambia el nombre del archivo o, para variables, usa --variables-file entrada/variables.json")
    return None
