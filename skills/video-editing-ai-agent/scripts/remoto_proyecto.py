#!/usr/bin/env python
"""Prepara un proyecto de Shotcut (.mlt) o de EffectCraft (.ecproj) para que viaje a otro equipo con lo que usa.

Devuelve el proyecto reescrito (bytes) y {ruta dentro de entrada/: archivo local}. Todas las referencias quedan
relativas al proyecto, asi que alla no depende de que existan las mismas carpetas. El proyecto original no se toca.
Si falta un archivo se dice aqui: melt, sin el, sale con exito y entrega un video vacio.
No viaja: las fuentes de letra instaladas ni los plug-ins.
"""
import json
import os
import re
import xml.etree.ElementTree as ET


class ProyectoIncompleto(Exception):
    pass


class _Archivos:
    """Reparte los archivos referenciados en media/m<n>/ (una carpeta por carpeta de origen: las secuencias siguen juntas)."""

    def __init__(self):
        self.carpetas, self.lista = {}, {}

    def carpeta(self, origen):
        return self.carpetas.setdefault(os.path.normcase(origen), f"media/m{len(self.carpetas) + 1}")

    def agregar(self, ruta):
        ruta = os.path.normpath(ruta)
        rel = self.carpeta(os.path.dirname(ruta)) + "/" + os.path.basename(ruta)
        self.lista[rel] = ruta
        return rel


def _absoluta(ruta, base):
    return os.path.normpath(ruta if os.path.isabs(ruta) else os.path.join(base, ruta))


def _secuencia(ruta):
    """Archivos de una secuencia de imagenes de MLT (nombre_%04d.png o carpeta/.all.png); [] si no es una."""
    carpeta, nombre = os.path.split(ruta)
    if nombre.startswith(".all."):
        patron = re.compile(r".*" + re.escape(nombre[4:]) + r"\Z", re.I)
    else:
        m = re.search(r"%0?(\d*)d", nombre)
        if not m:
            return []
        digitos = r"\d{%s}" % m.group(1) if m.group(1) else r"\d+"
        patron = re.compile(re.escape(nombre[:m.start()]) + digitos + re.escape(nombre[m.end():]) + r"\Z", re.I)
    if not os.path.isdir(carpeta):
        return []
    return [os.path.join(carpeta, n) for n in sorted(os.listdir(carpeta)) if patron.match(n)]


# ---------------- Shotcut / MLT

PROPIEDADES_ARCHIVO = ("resource", "warp_resource", "av.file", "av.filename", "luma", "composite.luma", "filename", "producer.resource")
SIN_ARCHIVO = ("color", "colour", "noise", "tone", "count", "blipflash", "xml-string", "qtext")


def mlt(ruta):
    ruta = os.path.abspath(ruta)
    try:
        arbol = ET.parse(ruta)
    except ET.ParseError as e:
        raise ProyectoIncompleto(f"{ruta} no es un proyecto MLT valido: {e}")
    raiz = arbol.getroot()
    if raiz.tag != "mlt":
        raise ProyectoIncompleto(f"{ruta} no es un proyecto MLT (falta <mlt>)")
    base = _absoluta(raiz.attrib.pop("root", "") or ".", os.path.dirname(ruta))
    for padre in list(raiz.iter()):
        for hijo in list(padre):
            if hijo.tag == "consumer":          # su destino es una ruta de este equipo; la salida la pone el comando
                padre.remove(hijo)
    archivos, faltan = _Archivos(), []
    for elemento in list(raiz.iter()):
        props = {p.get("name"): p for p in elemento.findall("property")}
        if not props:
            continue
        valor = lambda n: (props[n].text or "") if n in props else ""
        if valor("shotcut:proxy") == "1":        # con proxy, `resource` es la copia liviana: se manda el original
            original = valor("shotcut:resource")
            if not original or "resource" not in props:
                raise ProyectoIncompleto("el proyecto usa proxies y no guarda el original: desactiva proxies en Shotcut y guarda")
            velocidad = valor("mlt_service") == "timewarp" and valor("warp_speed")
            props["resource"].text = f"{velocidad}:{original}" if velocidad else original
            if "warp_resource" in props:
                props["warp_resource"].text = original
            elemento.remove(props.pop("shotcut:proxy"))
            elemento.remove(props.pop("shotcut:resource"))
        servicio = valor("mlt_service")
        for nombre, p in props.items():
            texto = (p.text or "").strip()
            if nombre.startswith(("shotcut:", "meta.", "mlt_")) or not texto or len(texto) > 500 or "\n" in texto or "://" in texto:
                continue
            prefijo = consulta = ""
            m = re.match(r"^(-?\d+(?:\.\d+)?:)(.+)$", texto)
            if m and servicio == "timewarp" and nombre == "resource":
                prefijo, texto = m.groups()
            if "?" in texto:
                texto, consulta = texto.split("?", 1)
                consulta = "?" + consulta
            if not texto or texto[0] in "%#<" or texto.startswith("0x"):
                continue
            completa = _absoluta(texto, base)
            if os.path.isfile(completa):
                p.text = prefijo + archivos.agregar(completa) + consulta
                continue
            serie = _secuencia(completa)
            if serie:
                for x in serie:
                    archivos.agregar(x)
                p.text = prefijo + archivos.carpeta(os.path.dirname(completa)) + "/" + os.path.basename(completa) + consulta
                continue
            parece_archivo = "/" in texto or "\\" in texto or re.search(r"\.[A-Za-z][A-Za-z0-9]{1,4}$", texto)
            if nombre in PROPIEDADES_ARCHIVO and parece_archivo and not (servicio in SIN_ARCHIVO and nombre == "resource"):
                faltan.append(completa)
    if faltan:
        raise ProyectoIncompleto("faltan archivos que usa el proyecto:\n  " + "\n  ".join(dict.fromkeys(faltan)))
    return ET.tostring(raiz, encoding="utf-8", xml_declaration=True), archivos.lista


# ---------------- EffectCraft

def ecproj(ruta):
    ruta = os.path.abspath(ruta)
    try:
        with open(ruta, encoding="utf-8-sig") as f:
            proyecto = json.load(f)
        proyecto["items"]
    except (ValueError, KeyError, TypeError):
        raise ProyectoIncompleto(f"{ruta} no es un proyecto .ecproj legible")
    base = os.path.dirname(ruta)
    archivos, faltan = _Archivos(), []

    def ver(valor, clave):
        if isinstance(valor, dict):
            return {k: v if re.search("render|output", k, re.I) else ver(v, k) for k, v in valor.items()}
        if isinstance(valor, list):
            return [ver(v, clave) for v in valor]
        if not isinstance(valor, str) or not valor or len(valor) > 500 or "\n" in valor:
            return valor
        es_ruta = clave in ("path", "sequence")          # aqui se admite relativa y tiene que existir
        if not es_ruta and not os.path.isabs(valor):
            return valor
        completa = _absoluta(valor, base)
        if os.path.isfile(completa):
            return archivos.agregar(completa)
        if es_ruta:
            faltan.append(completa)
        return valor

    nuevo = ver(proyecto, "")
    if faltan:
        raise ProyectoIncompleto("faltan archivos que usa el proyecto:\n  " + "\n  ".join(dict.fromkeys(faltan)))
    return json.dumps(nuevo, indent=2, ensure_ascii=False).encode("utf-8"), archivos.lista


PREPARAR = {".mlt": mlt, ".ecproj": ecproj}
