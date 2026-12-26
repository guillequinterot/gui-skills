"""Utilidades compartidas de los scripts kwr_*.py. Solo biblioteca estándar; ninguna llamada de red."""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
import urllib.parse

VACIAS = {"a", "al", "con", "como", "de", "del", "el", "en", "la", "las", "lo", "los", "o", "para", "por",
          "que", "un", "una", "y", "the", "of", "for", "to", "in", "and", "how", "what"}
PARAMETROS_SEGUIMIENTO = {"gclid", "fbclid", "srsltid", "msclkid", "gbraid", "wbraid"}


class ErrorKwr(Exception):
    """Error de entrada que se muestra sin traza."""


def preparar_consola() -> None:
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def aviso(texto: str) -> None:
    print(texto, file=sys.stderr)


def normalizar(texto: str) -> str:
    """Minúsculas y espacios simples; conserva tildes."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", texto or "")).strip().lower()


def clave(texto: str) -> str:
    """Clave de comparación: sin tildes ni signos, conserva la ñ. «Diseño Web?» == «diseño web»."""
    base = normalizar(texto).replace("ñ", "\0")
    base = "".join(c for c in unicodedata.normalize("NFD", base) if not unicodedata.combining(c))
    base = re.sub(r"[^\w\0+#]+", " ", base)
    return re.sub(r"\s+", " ", base).strip().replace("\0", "ñ")


def palabras_significativas(texto: str) -> list[str]:
    return [p for p in clave(texto).split() if p not in VACIAS]


def numero(valor) -> float | None:
    """Número de una celda. Los rangos («1K-10K») y el texto devuelven None: no se inventa un valor."""
    s = str(valor if valor is not None else "").strip().replace(" ", "")
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        return float(re.sub(r"[.,]", "", s))
    if re.fullmatch(r"\d+([.,]\d+)?", s):
        return float(s.replace(",", "."))
    return None


def fmt(n: float | None) -> str:
    if n is None:
        return ""
    return str(int(n)) if n == int(n) else str(n)


def es_si(valor) -> bool:
    return clave(str(valor or "")) in {"si", "s", "1", "true", "yes", "x"}


def leer_csv(ruta: str) -> tuple[list[str], list[dict]]:
    """CSV o TSV en UTF-8 (con o sin BOM). El separador (, ; o tabulador) sale de la cabecera."""
    try:
        with open(ruta, "r", encoding="utf-8-sig", newline="") as f:
            texto = f.read()
    except UnicodeDecodeError as exc:
        raise ErrorKwr(f"{ruta}: no está en UTF-8 ({exc.reason}). Guárdalo como «CSV UTF-8».") from exc
    except OSError as exc:
        raise ErrorKwr(f"no puedo leer {ruta}: {exc.strerror}") from exc
    if not texto.strip():
        raise ErrorKwr(f"{ruta}: está vacío")
    cabecera = texto.lstrip().splitlines()[0]
    sep = max((",", ";", "\t"), key=cabecera.count)
    lector = csv.DictReader(texto.splitlines(keepends=True), delimiter=sep)
    campos = [(c or "").strip().lower() for c in (lector.fieldnames or [])]
    filas = []
    for fila in lector:
        limpia = {(k or "").strip().lower(): (v or "").strip() for k, v in fila.items() if k is not None}
        if any(limpia.values()):
            filas.append(limpia)
    return campos, filas


def columna(campos: list[str], *nombres: str) -> str | None:
    return next((n for n in nombres if n in campos), None)


def celda_segura(valor) -> str:
    """Evita que un texto externo se ejecute como fórmula al abrir el CSV en una hoja de cálculo."""
    s = "" if valor is None else str(valor)
    if s[:1] in ("=", "+", "@", "\t", "\r") or (s[:1] == "-" and numero(s[1:]) is None):
        return "'" + s
    return s


def escribir_csv(ruta: str | None, campos: list[str], filas: list[dict]) -> None:
    """Sin ruta o con «-», escribe en la salida estándar."""
    def volcar(f):
        w = csv.writer(f, lineterminator="\n")
        w.writerow(campos)
        for fila in filas:
            w.writerow([celda_segura(fila.get(c, "")) for c in campos])

    if not ruta or ruta == "-":
        volcar(sys.stdout)
        return
    try:
        with open(ruta, "w", encoding="utf-8-sig", newline="") as f:
            volcar(f)
    except OSError as exc:
        raise ErrorKwr(f"no puedo escribir {ruta}: {exc.strerror}") from exc


def leer_lista(ruta: str) -> list[str]:
    """Un término por línea; se ignoran líneas vacías y las que empiezan por #."""
    try:
        with open(ruta, "r", encoding="utf-8-sig") as f:
            lineas = [l.strip() for l in f]
    except (OSError, UnicodeDecodeError) as exc:
        raise ErrorKwr(f"no puedo leer {ruta}: {exc}") from exc
    return [l for l in lineas if l and not l.startswith("#")]


def normalizar_url(url: str) -> str:
    """La misma página escrita de dos formas cuenta una vez: sin esquema, www, barra final, ancla ni seguimiento."""
    u = (url or "").strip()
    p = urllib.parse.urlsplit(u if "://" in u else "https://" + u)
    host = (p.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    consulta = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True)
                if not k.lower().startswith("utm_") and k.lower() not in PARAMETROS_SEGUIMIENTO]
    q = urllib.parse.urlencode(sorted(consulta))
    return host + p.path.rstrip("/") + ("?" + q if q else "")


def leer_serp(ruta: str, pais: str | None = None) -> dict[str, dict]:
    """keyword-serp.csv -> {clave: {keyword, pais, fecha, filas}}. Una fila sin url ni posición declara «sin resultados».
    Mezclar países no tiene sentido (la SERP cambia): se exige --pais. Con varias fechas se usa la más reciente."""
    campos, filas = leer_csv(ruta)
    faltan = [c for c in ("keyword", "posicion", "url") if c not in campos]
    if faltan:
        raise ErrorKwr(f"{ruta}: faltan columnas: {', '.join(faltan)}")
    if pais:
        filas = [f for f in filas if clave(f.get("pais", "")) == clave(pais)]
        if not filas:
            raise ErrorKwr(f"{ruta}: no hay filas del país {pais!r}")
    paises = {clave(f.get("pais", "")) for f in filas} - {""}
    if len(paises) > 1:
        raise ErrorKwr(f"{ruta}: hay varios países ({', '.join(sorted(paises))}); elige uno con --pais")
    grupos: dict[str, list[dict]] = {}
    for f in filas:
        k = clave(f.get("keyword", ""))
        if k:
            grupos.setdefault(k, []).append(f)
    serp: dict[str, dict] = {}
    for k, fs in grupos.items():
        fechas = sorted({f.get("fecha", "") for f in fs})
        if len(fechas) > 1:
            aviso(f"AVISO_FECHAS: «{fs[0]['keyword']}» tiene capturas de varias fechas; se usa {fechas[-1] or '(sin fecha)'}")
            fs = [f for f in fs if f.get("fecha", "") == fechas[-1]]
        utiles, vistas = [], set()
        for f in sorted((x for x in fs if x.get("url") or x.get("posicion")),
                        key=lambda x: numero(x.get("posicion")) or 10 ** 9):
            pos = numero(f.get("posicion"))
            if pos is None or pos < 1 or not f.get("url"):
                raise ErrorKwr(f"{ruta}: fila sin posición válida o sin url en «{f.get('keyword')}»")
            u = normalizar_url(f["url"])
            if u not in vistas:
                vistas.add(u)
                utiles.append({**f, "posicion": int(pos), "url_norm": u})
        serp[k] = {"keyword": normalizar(fs[0]["keyword"]), "pais": fs[0].get("pais", ""),
                   "fecha": fs[0].get("fecha", ""), "filas": utiles}
    return serp
