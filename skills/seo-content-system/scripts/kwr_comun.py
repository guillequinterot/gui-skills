"""Utilidades compartidas de los scripts kwr_*.py. Solo biblioteca estándar; ninguna llamada de red."""
from __future__ import annotations

import csv
import io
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


class Fila(dict):
    """Fila de un CSV que recuerda en qué línea del archivo empieza."""

    linea = 0


def leer_csv(ruta: str) -> tuple[list[str], list[Fila]]:
    """CSV o TSV en UTF-8 (con o sin BOM). El separador (, ; o tabulador) sale de la cabecera.
    Comillas mal cerradas, columnas de más o de menos y cabeceras repetidas detienen la lectura con su línea:
    seguir perdería o desplazaría datos sin avisar."""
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
    lector = csv.reader(io.StringIO(texto, newline=""), delimiter=sep, strict=True)
    campos: list[str] | None = None
    filas: list[Fila] = []
    linea = 1
    try:
        for celdas in lector:
            inicio, linea = linea, lector.line_num + 1
            celdas = [v.strip() for v in celdas]
            if not any(celdas):
                continue
            if campos is None:
                campos = [v.lower() for v in celdas]
                repetidas = sorted({v for v in campos if v and campos.count(v) > 1})
                if repetidas:
                    raise ErrorKwr(f"{ruta}: línea {inicio}: cabecera con columnas repetidas: {', '.join(repetidas)}")
                continue
            sobran_vacias = len(celdas) > len(campos) and not any(celdas[len(campos):])
            if len(celdas) != len(campos) and not sobran_vacias:
                raise ErrorKwr(f"{ruta}: línea {inicio}: tiene {len(celdas)} columnas y la cabecera {len(campos)} "
                               "(revisa separadores y comillas)")
            if sum(1 for n, v in zip(campos, celdas) if not n and v) > 1:
                raise ErrorKwr(f"{ruta}: línea {inicio}: hay datos en varias columnas sin nombre")
            fila = Fila(zip(campos, celdas))
            fila.linea = inicio
            filas.append(fila)
    except csv.Error as exc:
        raise ErrorKwr(f"{ruta}: línea {linea}: CSV mal formado, revisa las comillas ({exc})") from exc
    return campos or [], filas


def columna(campos: list[str], *nombres: str) -> str | None:
    return next((n for n in nombres if n in campos), None)


def fusionar_duplicados(ruta: str, filas: list[Fila], col_kw: str, col_vol: str | None = None,
                        col_prov: str | None = None, otras: tuple = ()) -> dict[str, dict]:
    """{clave: fila}. Repetir una keyword solo vale si las filas no se contradicen: los huecos se completan y un
    dato distinto detiene la lectura. Volumen y proveedor viajan juntos para no atribuir una cifra a otra fuente."""
    tabla: dict[str, dict] = {}
    vistos: dict[str, dict] = {}
    for f in filas:
        k = clave(f.get(col_kw, ""))
        if not k:
            continue
        datos = {}
        if col_vol and f.get(col_vol):
            n = numero(f[col_vol])
            datos["volumen o proveedor"] = (n if n is not None else normalizar(f[col_vol]),
                                            clave(f.get(col_prov, "")) if col_prov else "")
        for col in otras:
            if f.get(col):
                datos[col] = f[col] if col == "url_destino" else normalizar(f[col])
        previos = vistos.setdefault(k, {})
        for nombre, valor in datos.items():
            if nombre in previos and previos[nombre][0] != valor:
                raise ErrorKwr(f"{ruta}: línea {f.linea}: «{f.get(col_kw)}» repite la keyword de la línea "
                               f"{previos[nombre][1]} con otro {nombre}; deja una sola fila y vuelve a ejecutar")
            previos.setdefault(nombre, (valor, f.linea))
        if k not in tabla:
            tabla[k] = dict(f)
            continue
        actual = tabla[k]
        if col_vol and f.get(col_vol) and not actual.get(col_vol):
            actual[col_vol] = f[col_vol]
            if col_prov:
                actual[col_prov] = f.get(col_prov, "")
        for col, valor in f.items():
            if col not in (col_vol, col_prov) and valor and not actual.get(col):
                actual[col] = valor
    return tabla


def celda_segura(valor) -> str:
    """Evita que un texto externo se ejecute como fórmula al abrir el CSV en una hoja de cálculo."""
    s = "" if valor is None else str(valor)
    visible = re.sub(r"^[\s\x00-\x20\x7f-\x9f\u200b\ufeff]+", "", s)  # lo que queda tras espacios y controles
    if (s[:1] in ("\t", "\r", "\n") or visible[:1] in ("=", "+", "@")
            or (visible[:1] == "-" and numero(visible[1:]) is None)):
        return "'" + s
    return s


def escribir_csv(ruta: str | None, campos: list[str], filas: list[dict]) -> None:
    """Sin ruta o con «-», escribe en la salida estándar."""
    def volcar(f):
        w = csv.writer(f, lineterminator="\n")
        w.writerow([celda_segura(c) for c in campos])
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


def serp_sin_verificar(filas: list[dict], motor: str = "google") -> str:
    """Por qué una captura no vale como SERP localizada de ese buscador; vacío si vale.
    Sin procedencia declarada no se supone nada: un buscador que sirve de sustituto no es Google."""
    motivos = set()
    for f in filas:
        usado = f.get("motor", "")
        if clave(usado) != clave(motor):
            motivos.add(f"motor «{usado}», no {motor}" if usado else "sin motor")
        if not f.get("metodo"):
            motivos.add("sin método")
        if not es_si(f.get("localizacion_verificada")):
            motivos.add("localización sin verificar")
        if not f.get("pais"):
            motivos.add("sin país")
    return ", ".join(sorted(motivos))


def leer_serp(ruta: str, pais: str | None = None) -> dict[str, dict]:
    """keyword-serp.csv -> {clave: {keyword, pais, fecha, filas}}. Una fila sin url ni posición declara «sin resultados».
    Mezclar países no tiene sentido (la SERP cambia): se exige --pais. Con varias fechas se usa la más reciente.
    La posición es un entero desde 1 y no se repite dentro de una captura."""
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
        utiles, lineas = [], {}
        for f in fs:
            texto_pos, url = f.get("posicion", ""), f.get("url", "")
            if not texto_pos and not url:
                continue
            donde = f"{ruta}: línea {f.linea}: «{f.get('keyword')}»"
            if not re.fullmatch(r"[0-9]+", texto_pos) or int(texto_pos) < 1:
                raise ErrorKwr(f"{donde}: posición {texto_pos!r} no válida (entero desde 1)")
            if not url:
                raise ErrorKwr(f"{donde}: la posición {texto_pos} no trae url")
            pos = int(texto_pos)
            if pos in lineas:
                raise ErrorKwr(f"{donde}: posición {pos} repetida (ya está en la línea {lineas[pos]})")
            lineas[pos] = f.linea
            utiles.append({**f, "posicion": pos, "url_norm": normalizar_url(url)})
        utiles.sort(key=lambda x: x["posicion"])
        serp[k] = {"keyword": normalizar(fs[0]["keyword"]), "pais": fs[0].get("pais", ""),
                   "fecha": fs[0].get("fecha", ""), "filas": utiles}
    return serp
