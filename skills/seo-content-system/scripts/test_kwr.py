"""Pruebas de los scripts kwr_*.py, sin red. Ejecutar: python -I test_kwr.py"""
import os
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, AQUI)
import kwr_comun as c  # noqa: E402
import kwr_expandir as ex  # noqa: E402
import kwr_fuentes_gratis as fg  # noqa: E402
import kwr_limpiar as lim  # noqa: E402
import kwr_serp_agrupar as ag  # noqa: E402
import kwr_veredicto as ve  # noqa: E402

fallos = 0
c.preparar_consola()


def ok(cond, nombre):
    global fallos
    print(("OK    " if cond else "FALLA ") + nombre)
    fallos += 0 if cond else 1


def error(fn):
    try:
        fn()
    except c.ErrorKwr:
        return True
    return False


def escribir(ruta, texto, codificacion="utf-8"):
    with open(ruta, "w", encoding=codificacion, newline="") as f:
        f.write(texto)
    return ruta


print("--- comunes")
ok(c.clave("¿Diseño  Web?") == "diseño web" and c.clave("cómo") == c.clave("como"), "la clave ignora tildes y signos")
ok(c.clave("año") != c.clave("ano"), "la clave conserva la ñ")
ok(c.numero("1.200") == 1200 and c.numero("0,5") == 0.5 and c.numero("1K-10K") is None, "números: miles, decimales y rangos (sin inventar)")
ok(c.normalizar_url("HTTPS://www.Ejemplo.example/A/?utm_source=x&b=1#c") == c.normalizar_url("http://ejemplo.example/A?b=1"), "una URL escrita de dos formas es la misma")
ok(c.normalizar_url("https://a.example/x?id=1") != c.normalizar_url("https://a.example/x?id=2"), "los parámetros que cambian la página se conservan")
ok(c.celda_segura("=HYPERLINK(1)").startswith("'") and c.celda_segura("-5") == "-5", "un texto que parece fórmula queda como texto")

print("--- expandir")
f = ex.expandir(["Decoración de Interiores", "decoracion de interiores", "diseño de interiores"])
consultas = [x["consulta"] for x in f]
ok(consultas[:2] == ["decoración de interiores", "diseño de interiores"], "semillas con y sin tilde no se duplican")
ok(len({c.clave(x) for x in consultas}) == len(consultas), "no hay consultas repetidas")
ok("qué es diseño de interiores" in consultas and "diseño de interiores precio" in consultas and "diseño de interiores ñ" in consultas, "modificadores antes, después y alfabeto con ñ")
ok(all("sin volumen" in x["fuente"] for x in f), "todo sale marcado como hipótesis sin volumen")
ok(len(ex.expandir(["x"], alfabeto=False)) == 10, "--sin-alfabeto deja semilla + 9 modificadores")

print("--- limpiar")
campos = ["keyword", "volumen", "proveedor"]
filas = [{"keyword": "Pintura Fachadas", "volumen": "100", "proveedor": "planner"},
         {"keyword": "pintura fachadas", "volumen": "90", "proveedor": "planner"},
         {"keyword": "pintura marcax", "volumen": "10", "proveedor": "planner"},
         {"keyword": "pintura gratis", "volumen": "10", "proveedor": "planner"},
         {"keyword": "la pintura (grupo musical)", "volumen": "", "proveedor": ""},
         {"keyword": "fachada ventilada", "volumen": "300", "proveedor": "otra"},
         {"keyword": "pintura gratisima", "volumen": "", "proveedor": ""},
         {"keyword": "???", "volumen": "", "proveedor": ""}]
_, limpias, fuera = lim.limpiar(campos, filas, ["gratis"], ["marcax"],
                                {c.clave("la pintura (grupo musical)"): "homónimo"}, "planner")
por_kw = {x["keyword"]: x for x in limpias}
ok(por_kw["pintura fachadas"]["volumen"] == "100", "al deduplicar NO se suman volúmenes")
ok(sorted(x["motivo"].split(":")[0] for x in fuera) == sorted(["duplicado de", "marca de competidor", "término negativo", "juicio de relevancia", "vacía o solo signos"]), "cada descarte queda guardado con su motivo")
ok("pintura gratisima" in por_kw, "la negativa coincide por palabra completa, no por trozo")
ok(por_kw["fachada ventilada"]["volumen"] == "" and por_kw["fachada ventilada"]["volumen_otra_fuente"] == "otra: 300", "el volumen de otra fuente se anota aparte")
ok(len(limpias) + len(fuera) == len(filas), "ninguna fila desaparece en silencio")
ok(error(lambda: lim.limpiar(["otra"], [{"otra": "x"}])), "sin columna keyword se detiene")
ok(error(lambda: lim.limpiar(["keyword", "volumen"], [{"keyword": "x", "volumen": "5"}], proveedor="planner")), "--proveedor sin columna de proveedor no vacía volúmenes en silencio")

print("--- agrupar")


def serp_de(mapa, **extra):
    return {c.clave(k): {"keyword": k, "pais": "CO", "fecha": "2026-01-01",
                         "filas": [{"posicion": i, "url_norm": u, **extra} for i, u in enumerate(v, 1)]}
            for k, v in mapa.items()}


s = serp_de({"alfa": list("abcdefghij"), "alfa beta": ["a", "b", "c", "k", "l", "m"],
             "alfa beta gama": ["k", "l", "m", "n", "o"], "delta": list("pqrst"), "delta dos": ["p", "q", "u", "v", "w"]})
pares, grupos = ag.agrupar(s, {"alfa": 100})
g = {x["keyword"]: x for x in grupos}
ok(g["alfa beta"]["decision"] == "unir" and g["alfa beta"]["pilar"] == "alfa", "3 URL comunes con el pilar = unir")
ok(g["alfa beta gama"]["cluster"] != g["alfa"]["cluster"], "A~B y B~C sin A~C no se unen solas")
ok(g["delta dos"]["decision"] == "pilar" and g["delta dos"]["revisar_con"] == "delta" and g["delta dos"]["urls_comunes_revisar"] == 2, "2 URL comunes: lo decide una persona")
ok("misma SERP" in g["alfa beta"]["nota"], "se avisa la falsa long tail")
ok({p["decision"] for p in pares} == {"unir", "revisar"}, "los pares traen su decisión")
_, grupos = ag.agrupar(s, forzados=["alfa beta"])
ok({x["keyword"]: x for x in grupos}["alfa"]["pilar"] == "alfa beta", "el pilar que decide una persona manda")
_, grupos = ag.agrupar(serp_de({"uno": []}), nombres={"dos": "dos"})
ok(all(x["decision"] == "sin_serp" for x in grupos) and len(grupos) == 2, "sin SERP no se agrupa nada")
ok(error(lambda: ag.agrupar(s, unir_desde=2, separar_hasta=2)), "umbrales incoherentes se rechazan")

print("--- veredicto")


def res(tipos, autoridades=None, marcas=(), metrica="DR"):
    autoridades = autoridades or [70] * len(tipos)
    return [{"posicion": i, "url_norm": f"u{i}", "tipo_resultado": t, "autoridad": str(a), "metrica": metrica,
             "es_marca": "si" if i in marcas else "no"} for i, (t, a) in enumerate(zip(tipos, autoridades), 1)]


P = {"tipo_sitio": "contenido", "autoridad_max_debil": 30, "metrica": "DR", "top_n_debil": 5, "proporcion_domina": 0.6}
ed = ["editorial"] * 10
r = ve.juzgar(res(ed, [80, 70, 20] + [70] * 7), None, P)
ok(r["veredicto"] == "ir" and "posición 3" in r["razon"], "ir: hay un débil editorial en el top 5")
r = ve.juzgar(res(ed, [70] * 6 + [5] * 4), None, P)
ok(r["veredicto"] == "quiza" and "sin hueco" in r["razon"], "quiza: el débil solo está fuera de la ventana")
ok("navegacional" in ve.juzgar(res(ed, marcas=range(1, 8)), None, P)["razon"], "saltar: SERP de marca")
ok("medios grandes" in ve.juzgar(res(["medio"] * 7 + ["editorial"] * 3), None, P)["razon"], "saltar: dominan medios o agregadores")
ok("nada editorial" in ve.juzgar(res(["referencia"] * 10), None, P)["razon"], "saltar: no posiciona nada editorial")
r = ve.juzgar(res(["producto"] * 7 + ["editorial"] * 3), None, P)
ok(r["veredicto"] == "saltar" and "transaccional" in r["razon"], "saltar: SERP transaccional")
ok("comunidades" in ve.juzgar(res(["comunidad"] * 7 + ["editorial"] * 3), None, P)["razon"], "saltar: dominan comunidades")
r = ve.juzgar(res(["producto"] * 10, [80, 20] + [80] * 8), None, {**P, "tipo_sitio": "tienda"})
ok(r["veredicto"] == "ir", "una tienda no descarta por transaccional ni por no haber editorial")
r = ve.juzgar(res(ed), 20, {**P, "volumen_min": 50})
ok(r["veredicto"] == "saltar" and "mínimo" in r["razon"], "saltar: volumen bajo el mínimo del proyecto")
ok(ve.juzgar(res(ed), None, {**P, "volumen_min": 50})["veredicto"] == "quiza", "sin volumen conocido no se filtra por volumen")
ok("no es un número" in ve.juzgar(res(ed), None, {**P, "volumen_min": 50}, "1K-10K")["razon"], "un volumen en rango no se filtra y lo dice")
r = ve.juzgar([], 500, P)
ok(r["veredicto"] == "sin_serp" and r["formato"] == "" and r["autoridad_mas_debil"] == "", "sin SERP no inventa veredicto, formato ni autoridad")
vacios = {"tipo_sitio": "contenido", "top_n_debil": 5}
r = ve.juzgar(res(["producto"] * 7 + ["editorial"] * 3, [5] * 10), 1, vacios)
ok(r["veredicto"] == "quiza" and "sin umbral" in r["razon"] and "señal sin filtrar" in r["razon"], "umbrales vacíos = no filtra: avisa la señal y decide una persona")
r = ve.juzgar(res(ed, [5] * 10, metrica="DA"), None, P)
ok(r["veredicto"] == "quiza" and "otra métrica" in r["razon"], "DA no se compara con un umbral de DR")
r = ve.juzgar(res(ed, [""] * 10), None, P)
ok(r["veredicto"] == "quiza" and "falta autoridad" in r["razon"], "sin autoridad no afirma que no hay hueco")
r = ve.juzgar(res(["referencia"] * 2), None, P)
ok(r["veredicto"] == "quiza" and "incompleta" in r["razon"], "con 2 resultados capturados no descarta")
ok(ve.juzgar(res(ed, [10] * 10, marcas=(1,)), None, P)["razon"].startswith("resultado débil en la posición 2"), "una página de marca no cuenta como hueco")
ok(error(lambda: ve.leer_parametros(None, {"tipo_sitio": "contenido", "autoridad_max_debil": "30"})), "umbral de autoridad sin métrica se rechaza")
ok(error(lambda: ve.leer_parametros(None, {})), "tipo_sitio es obligatorio")
ok(error(lambda: ve.evaluar({}, {**P, "volumen_min": 5}, {"a": {"keyword": "a", "volumen": "9", "proveedor": "x"}, "b": {"keyword": "b", "volumen": "9", "proveedor": "y"}})), "volumen_min con dos fuentes se rechaza")

print("--- fuentes gratis (sin red)")
rss = ('<?xml version="1.0"?><rss xmlns:ht="https://trends.google.com/trending/rss" version="2.0"><channel><item>'
       '<title>tema inventado</title><ht:approx_traffic>200+</ht:approx_traffic><pubDate>hoy</pubDate>'
       '<ht:news_item><ht:news_item_title>nota</ht:news_item_title></ht:news_item></item></channel></rss>').encode()
t = fg.leer_tendencias(rss, "CO", "2026-01-01")
ok(t == [{**t[0], "termino": "tema inventado", "trafico_aproximado": "200+", "noticias": "nota"}], "lee el RSS de tendencias")
ok(error(lambda: fg.leer_tendencias(b'<!DOCTYPE x [<!ENTITY a "b">]><rss/>', "CO", "")), "rechaza XML con entidades")
v = fg.leer_vistas(b'{"items":[{"project":"es.wikipedia","article":"X","timestamp":"2026020100","views":7}]}', "")
ok(v[0]["mes"] == "2026-02" and v[0]["vistas"] == 7, "lee Pageviews")
url = fg.url_vistas("Diseño de interiores", "es.wikipedia", "2026-01", "2026-02")
ok(url.startswith("https://wikimedia.org/api/rest_v1/") and "Dise%C3%B1o_de_interiores" in url and url.endswith("/2026010100/2026022800"), "arma la URL oficial con el mes completo")
ok(error(lambda: fg.url_vistas("x", "otro.example", "2026-01", "2026-02")), "solo proyectos de Wikipedia")
ok("@" not in fg.AGENTE and "http" not in fg.AGENTE, "el User-Agent no lleva datos personales")

print("--- cadena completa por línea de comandos (ejemplo inventado)")
EJ = os.path.join(AQUI, "..", "assets", "examples", "kwr")


def correr(script, *args):
    return subprocess.run([sys.executable, "-I", os.path.join(AQUI, script), *args],
                          capture_output=True, text=True, encoding="utf-8")


with tempfile.TemporaryDirectory() as tmp:
    d = lambda n: os.path.join(tmp, n)
    e = lambda n: os.path.join(EJ, n)
    r1 = correr("kwr_expandir.py", "--archivo-semillas", e("semillas.txt"), "--salida", d("consultas.csv"))
    r2 = correr("kwr_limpiar.py", e("crudo.csv"), "--negativas", e("negativas.txt"), "--marcas", e("marcas.txt"), "--descartes", e("descartes.csv"), "--proveedor", "ejemplo-planner", "--salida", d("limpio.csv"), "--descartadas", d("descartadas.csv"))
    r3 = correr("kwr_serp_agrupar.py", e("keyword-serp.csv"), "--volumenes", d("limpio.csv"), "--grupos", d("grupos.csv"), "--pares", d("pares.csv"))
    args = ("kwr_veredicto.py", e("keyword-serp.csv"), "--config", e("proyecto.json"), "--keywords", d("limpio.csv"), "--grupos", d("grupos.csv"), "--salida", d("veredicto.csv"))
    r4 = correr(*args)
    ok(all(x.returncode == 0 for x in (r1, r2, r3, r4)), "los cuatro pasos terminan bien" + "".join(x.stderr for x in (r1, r2, r3, r4) if x.returncode))
    _, filas = c.leer_csv(d("veredicto.csv"))
    ver = {x["keyword"]: x["veredicto"] for x in filas}
    ok(ver.get("huerta en casa") == "ir" and ver.get("huerta hidropónica casera") == "quiza" and ver.get("comprar semillas de hortalizas") == "saltar" and ver.get("tienda huerta verde") == "saltar" and ver.get("compostera casera") == "sin_serp", "veredictos esperados del ejemplo")
    ok(all(x["revisado_por"] == "" for x in filas), "revisado_por queda para una persona")
    escribir(d("veredicto.csv"), "keyword,revisado_por\nhuerta en casa,alguien\n")
    ok(correr(*args).returncode == 2 and correr(*args, "--forzar").returncode == 0, "no pisa una revisión humana sin --forzar")
    escribir(d("excel.csv"), "keyword;volumen\nimpermeabilización;1.200\n", "utf-8-sig")
    campos, filas = c.leer_csv(d("excel.csv"))
    ok(campos == ["keyword", "volumen"] and c.numero(filas[0]["volumen"]) == 1200, "lee el CSV de Excel en español (punto y coma, BOM)")
    escribir(d("vacio.xml"), "")
    r6 = correr("kwr_fuentes_gratis.py", "tendencias", "--desde-archivo", d("vacio.xml"))
    ok(r6.returncode == 2 and "XML" in r6.stderr, "un archivo guardado vacío no dispara una petición a la red")
    escribir(d("latin.csv"), "keyword\ndiseño\n", "latin-1")
    r5 = correr("kwr_serp_agrupar.py", d("latin.csv"))
    ok(r5.returncode == 2 and "UTF-8" in r5.stderr and "Traceback" not in r5.stderr, "un archivo que no es UTF-8 falla con un mensaje claro")
    escribir(d("dos.csv"), "keyword,pais,posicion,url\na,CO,1,https://x.example\na,MX,1,https://y.example\n")
    ok(correr("kwr_serp_agrupar.py", d("dos.csv")).returncode == 2 and correr("kwr_serp_agrupar.py", d("dos.csv"), "--pais", "CO").returncode == 0, "no mezcla países")

print("\nRESULTADO:", "TODO CORRECTO" if fallos == 0 else "%d fallo(s)" % fallos)
sys.exit(1 if fallos else 0)
