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


PROC = {"motor": "google", "metodo": "manual_incognito", "localizacion_verificada": "si", "pais": "CO"}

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
ok("qué es diseño de interiores" in consultas and "diseño de interiores precio" in consultas, "modificadores antes y después")
ok(all("sin volumen" in x["fuente"] for x in f), "todo sale marcado como hipótesis sin volumen")
ok(len(ex.expandir(["x"], alfabeto=False)) == 7, "por defecto: semilla + 6 frases completas")
cortadas = ("cómo landing page", "landing page para", "landing page vs", "landing page a")
for idioma in ("es", "en"):
    filas_ = ex.expandir(["landing page", "rediseño web"], idioma)
    ok(all(x["uso"] == "consulta" for x in filas_)
       and not any(x["consulta"] in cortadas or x["consulta"].split()[-1] in ex.ABIERTAS for x in filas_),
       f"sin frases cortadas por defecto ({idioma})")
con_prefijos = ex.expandir(["landing page"], prefijos=True)
uso = {x["consulta"]: x["uso"] for x in con_prefijos}
ok(all(uso.get(x) == "prefijo" for x in cortadas) and "landing page ñ" in uso and uso["precio de landing page"] == "consulta",
   "--prefijos añade las abiertas y el alfabeto, marcados como prefijo")
ok(not any(x["tipo"] == "alfabeto" for x in ex.expandir(["x"], prefijos=True, alfabeto=False)), "--sin-alfabeto con prefijos")
propias = ex.expandir(["x"], mods={"antes": [], "despues": ["para"], "plantilla": ["cómo elegir {semilla}"]})
ok({p["consulta"]: p["uso"] for p in propias} == {"x": "consulta", "x para": "prefijo", "cómo elegir x": "consulta"},
   "las plantillas propias se completan y lo que acaba abierto queda como prefijo")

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

print("--- limpiar con métricas de Search Console")
cg = ["keyword", "impresiones", "clics", "ctr", "posicion"]
var = [{"keyword": "página web", "impresiones": "10", "clics": "2", "ctr": "0.2000", "posicion": "5"},
       {"keyword": "pagina web", "impresiones": "20", "clics": "1", "ctr": "0.0500", "posicion": "15"}]
_, lg, fg_ = lim.limpiar(cg, var)
ok(sorted(x["impresiones"] for x in lg) == ["10", "20"] and not fg_ and all("sin sumar" in x["gsc_nota"] for x in lg),
   "sin saber el origen no se suma ni se pierde ninguna fila")
_, lg, fg_ = lim.limpiar(cg, var, misma_exportacion=True)
ok(len(lg) == 1 and (lg[0]["impresiones"], lg[0]["clics"], lg[0]["ctr"], lg[0]["posicion"]) == ("30", "3", "0.1000", "11.67"),
   "variantes disjuntas: suma clics e impresiones, recalcula CTR y posición ponderada")
ok(len(fg_) == 1 and fg_[0]["impresiones"] == "20" and lg[0]["gsc_nota"] == "suma de 2 filas (líneas 2, 3)", "queda rastro de lo sumado")
origen = {"propiedad": "sc-domain:ejemplo.example", "desde": "2026-01-01", "hasta": "2026-03-31", "pais": "col"}
con_o = [{**x, **origen} for x in var]
_, lg, _f = lim.limpiar(cg + list(origen), con_o)
ok(len(lg) == 1 and lg[0]["impresiones"] == "30", "con propiedad y periodo en columnas no hace falta declararlo")
for campo, otro in (("pais", "esp"), ("hasta", "2026-06-30"), ("propiedad", "sc-domain:otra.example")):
    _, lg, _f = lim.limpiar(cg + list(origen), [con_o[0], {**con_o[1], campo: otro}], misma_exportacion=True)
    ok(len(lg) == 2 and sum(int(x["impresiones"]) for x in lg) == 30 and all(x["gsc_nota"] for x in lg),
       f"distinto {campo}: no se une")
_, lg, _f = lim.limpiar(cg, [var[0], {**var[0], "impresiones": "7"}], misma_exportacion=True)
ok(len(lg) == 2 and all("solapadas" in x["gsc_nota"] for x in lg), "la misma consulta repetida es solapamiento: decide una persona")
_, lg, _f = lim.limpiar(cg, [var[0], {**var[1], "posicion": ""}], misma_exportacion=True)
ok(len(lg) == 2 and all("faltan métricas" in x["gsc_nota"] for x in lg), "con una métrica ausente no se suma a medias")
_, lg, _f = lim.limpiar(["query", "impressions", "clicks", "ctr", "position"],
                        [{"query": "diseño gráfico", "impressions": "1.200", "clicks": "40", "ctr": "3,33%", "position": "2,5"},
                         {"query": "diseño grafico", "impressions": "300", "clicks": "5", "ctr": "1,67%", "position": "12,345"}],
                        misma_exportacion=True)
ok((lg[0]["impressions"], lg[0]["clicks"], lg[0]["ctr"], lg[0]["position"]) == ("1500", "45", "3.00%", "4.47"),
   "cabeceras en inglés, miles, CTR en porcentaje y decimales de tres cifras")
ok(lim.decimal("0.033") == 0.033 and lim.entero("1.200") == 1200 and lim.entero("3.5") is None, "un decimal no se lee como miles")
_, lg, fg_ = lim.limpiar(cg + ["volumen", "proveedor"],
                         [{**var[0], "volumen": "", "proveedor": ""},
                          {"keyword": "pagina web", "impresiones": "", "clics": "", "ctr": "", "posicion": "",
                           "volumen": "500", "proveedor": "planner"}])
ok(len(lg) == 1 and (lg[0]["impresiones"], lg[0]["volumen"], lg[0]["proveedor"]) == ("10", "500", "planner") and len(fg_) == 1,
   "una fila sin métricas no bloquea y su volumen no se pierde")
_, lg, _f = lim.limpiar(cg + ["sospechosa"], [{**var[0], "sospechosa": ""}, {**var[1], "sospechosa": "sospechosa, sin confirmar"}],
                        misma_exportacion=True)
ok(len(lg) == 1 and lg[0]["sospechosa"] == "sospechosa, sin confirmar", "la marca de sospechosa no separa ni se pierde al sumar")

print("--- agrupar")


def serp_de(mapa, **extra):
    return {c.clave(k): {"keyword": k, "pais": "CO", "fecha": "2026-01-01",
                         "filas": [{"posicion": i, "url_norm": u, **PROC, **extra} for i, u in enumerate(v, 1)]}
            for k, v in mapa.items()}


s = serp_de({"alfa": list("abcdefghij"), "alfa beta": ["a", "b", "c", "k", "l", "m"],
             "alfa beta gama": ["k", "l", "m", "n", "o"], "delta": list("pqrst"), "delta dos": ["p", "q", "u", "v", "w"]})
pares, grupos = ag.agrupar(s, {"alfa": 100})
g = {x["keyword"]: x for x in grupos}
ok(g["alfa beta"]["decision"] == "unir" and g["alfa beta"]["pilar"] == "alfa", "3 URL comunes con el pilar = unir")
ok(g["alfa beta gama"]["cluster"] != g["alfa"]["cluster"], "A~B y B~C sin A~C no se unen solas")
ok(g["delta dos"]["decision"] == "pilar" and g["delta dos"]["revisar_con"] == "delta" and g["delta dos"]["urls_comunes_revisar"] == 2, "2 URL comunes: lo decide una persona")
ok("misma SERP" in g["alfa beta"]["nota"], "se avisa la falsa long tail")
ok({p["decision"] for p in pares} == {"unir", "revisar", "separar"}, "los pares traen su decisión")
_, grupos = ag.agrupar(s, forzados=["alfa beta"])
ok({x["keyword"]: x for x in grupos}["alfa"]["pilar"] == "alfa beta", "el pilar que decide una persona manda")
_, grupos = ag.agrupar(serp_de({"uno": []}), nombres={"dos": "dos"})
ok(all(x["decision"] == "sin_serp" for x in grupos) and len(grupos) == 2, "sin SERP no se agrupa nada")
ok(error(lambda: ag.agrupar(s, unir_desde=2, separar_hasta=2)), "umbrales incoherentes se rechazan")
for caso, cambio in (("sin motor", {"motor": ""}), ("otro buscador", {"motor": "bing"}), ("sin método", {"metodo": ""}),
                     ("sin verificar", {"localizacion_verificada": "no"}), ("sin país", {"pais": ""})):
    pares_, grupos = ag.agrupar(serp_de({"uno": list("abcde"), "uno dos": list("abcde")}, **cambio))
    ok(all(x["decision"] == "sin_verificar" and x["cluster"] == "" for x in grupos)
       and pares_[0]["decision"] == "pista_sin_verificar" and pares_[0]["urls_comunes"] == 5, f"SERP {caso}: no agrupa, queda pista")
ok(error(lambda: ag.agrupar(serp_de({"uno": ["a"]}, motor=""), forzados=["uno"])), "no se fuerza un pilar sin verificar")

print("--- veredicto")


def res(tipos, autoridades=None, marcas=(), metrica="DR"):
    autoridades = autoridades or [70] * len(tipos)
    return [{"posicion": i, "url_norm": f"u{i}", "tipo_resultado": t, "autoridad": str(a), "metrica": metrica,
             "es_marca": "si" if i in marcas else "no", **PROC} for i, (t, a) in enumerate(zip(tipos, autoridades), 1)]


P = {"tipo_sitio": "contenido", "autoridad_max_debil": 30, "metrica": "DR", "top_n_debil": 5, "proporcion_domina": 0.6}
ed = ["editorial"] * 10
r = ve.juzgar(res(ed, [80, 70, 20] + [70] * 7), None, P)
ok(r["veredicto"] == "ir" and "posición 3" in r["razon"], "ir: hay un débil editorial en el top 5")
r = ve.juzgar(res(ed, [70] * 6 + [5] * 4), None, P)
ok(r["veredicto"] == "quiza" and "sin hueco" in r["razon"], "quiza: el débil solo está fuera de la ventana")
ok("navegacional" in ve.juzgar(res(ed, marcas=range(1, 8)), None, P)["razon"], "saltar: SERP de marca")
ok("medios grandes" in ve.juzgar(res(["medio"] * 7 + ["editorial"] * 3), None, P)["razon"], "saltar: dominan medios o agregadores")
r = ve.juzgar(res(["referencia"] * 10), None, {**P, "saltar_sin_editorial": True})
ok(r["veredicto"] == "saltar" and "nada editorial" in r["razon"], "saltar: no posiciona nada editorial (si se configura)")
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
# Alta 1: nada se descarta sin un parámetro configurado
sin_config = ve.leer_parametros(None, {"tipo_sitio": "contenido"})
for n in (5, 10):
    r = ve.juzgar(res(["producto"] * n), 1, sin_config)
    ok(r["veredicto"] == "quiza", f"parámetros vacíos no descartan ({n} resultados)")
r = ve.juzgar(res(["producto"] * 10), None, sin_config)
ok("señal sin filtrar: no posiciona nada editorial" in r["razon"], "la ausencia editorial sin configurar es solo una señal")
ok(ve.leer_parametros(None, {"tipo_sitio": "contenido", "saltar_sin_editorial": "no"})["saltar_sin_editorial"] is False
   and error(lambda: ve.leer_parametros(None, {"tipo_sitio": "contenido", "saltar_sin_editorial": "quizá"})), "saltar_sin_editorial es si o no")

# Alta 2: sin las posiciones 1-10 y 1-N no se afirma dominancia, ausencia ni hueco
todo = {**P, "saltar_sin_editorial": True}
cola = [{**x, "posicion": x["posicion"] + 5} for x in res(["producto"] * 5, [90] * 5)]
r = ve.juzgar(cola, None, todo)
ok(r["veredicto"] == "quiza" and "faltan las posiciones 1, 2, 3, 4, 5" in r["razon"] and r["formato"] == ""
   and "transaccional" not in r["razon"] and "nada editorial" not in r["razon"], "solo las posiciones 6-10: quiza y dice qué falta")
r = ve.juzgar(res(["editorial"] * 5, [10] * 5), None, todo)
ok(r["veredicto"] == "quiza" and "débil en la posición 1" in r["razon"] and "datos parciales" in r["razon"], "con datos parciales no pasa de quiza aunque vea un débil")
ok(ve.juzgar(res(["editorial"] * 5, [10] * 5), None, {k: v for k, v in P.items() if k != "proporcion_domina"})["veredicto"] == "ir", "sin reglas sobre el top 10 basta la ventana 1-N completa")
r = ve.juzgar(res(["editorial"] * 10, [10] * 10)[1:], None, {k: v for k, v in P.items() if k != "proporcion_domina"})
ok(r["veredicto"] == "quiza" and "capturar las posiciones 1" in r["razon"], "un hueco en la ventana 1-N no permite «ir»")
r = ve.juzgar(res(["producto"] * 9 + [""]), None, todo)
ok(r["veredicto"] == "quiza" and "clasificar las posiciones 10" in r["razon"], "sin clasificar no se descarta")
ok(ve.juzgar(res(ed, [10] * 10), None, {**P, "volumen_min": 50})["veredicto"] == "quiza", "con mínimo de volumen y sin volumen no pasa de quiza")
ok(error(lambda: ve.juzgar(res(ed) + res(ed)[:1], None, P)), "juzgar rechaza posiciones repetidas")
ok(error(lambda: ve.leer_parametros(None, {"tipo_sitio": "tienda", "top_n_debil": "20"})), "la ventana no pasa del top 10")
r = ve.juzgar(res(ed, [10] * 10), 5, {**P, "volumen_min": 50}, "5", "5 frente a 90")
ok(r["veredicto"] == "quiza" and "conflicto" in r["razon"], "un volumen en conflicto no filtra ni permite «ir»")

ok(error(lambda: ve.evaluar({}, {**P, "volumen_min": 5}, {"a": {"keyword": "a", "volumen": "9", "proveedor": "x"}, "b": {"keyword": "b", "volumen": "9", "proveedor": "y"}})), "volumen_min con dos fuentes se rechaza")

# SERP sin procedencia: pista, nunca ranking
proxy = [{**x, "motor": "websearch", "localizacion_verificada": "no"} for x in res(ed, [10] * 10)]
r = ve.juzgar(proxy, None, P)
ok(r["veredicto"] == "quiza" and r["serp_calidad"] == "no_verificada" and "pista" in r["razon"]
   and "posición" not in r["razon"] and r["formato"] == "" and r["autoridad_mas_debil"] == "", "una SERP aproximada no da ir, ranking ni formato")
r = ve.juzgar([{**x, "localizacion_verificada": ""} for x in res(["producto"] * 10)], None, {**P, "saltar_sin_editorial": True})
ok(r["veredicto"] == "quiza", "una SERP sin verificar tampoco descarta")
ok(ve.juzgar(proxy, 5, {**P, "volumen_min": 50})["veredicto"] == "saltar", "el mínimo de volumen no depende de la SERP")
ok(ve.juzgar(res(ed, [10] * 10), None, P)["serp_calidad"] == "verificada", "con motor, método, país y localización: verificada")
ok(ve.juzgar([{**x, "motor": "bing"} for x in res(ed, [10] * 10)], None, {**P, "motor": "bing"})["veredicto"] == "ir", "motor es parámetro del proyecto")

# tipo servicio
r = ve.juzgar(res(["servicio"] * 10), None, P)
ok("fuera de la lista" not in r["razon"] and r["tipos_serp"] == "servicio:10" and r["formato"] == "servicio", "«servicio» es un tipo admitido")

# lectura provisional, evidencia y limitaciones
sv = {"alfa": {"keyword": "alfa", "pais": "CO", "fecha": "2026-01-01", "filas": res(ed)}}
kws = {"alfa": {"keyword": "alfa", "lectura_provisional": "parece informativa", "evidencia": "dos fuentes"}}
f_ = ve.evaluar(sv, {"tipo_sitio": "contenido", "top_n_debil": 5}, kws)[0]
ok(f_["lectura_provisional"] == "parece informativa" and f_["veredicto"] == "quiza" and f_["revisado_por"] == "",
   "la lectura provisional se conserva y no se vuelve «ir»")
ok("dos fuentes" in f_["evidencia"] and "google/manual_incognito" in f_["evidencia"] and f_["serp_fuente"] == "google/manual_incognito",
   "la evidencia dice fuente y método")
ok("sin umbral de autoridad" in f_["limitaciones"] and "sin volumen" in f_["limitaciones"], "las limitaciones quedan escritas")
otra_vez = ve.evaluar(sv, {"tipo_sitio": "contenido", "top_n_debil": 5}, {"alfa": f_})[0]
ok((otra_vez["evidencia"], otra_vez["limitaciones"]) == (f_["evidencia"], f_["limitaciones"]), "reusar la salida no acumula textos")

print("--- entradas mal formadas o contradictorias")
with tempfile.TemporaryDirectory() as tmp:
    a = lambda texto, n="x.csv": escribir(os.path.join(tmp, n), texto)

    def mensaje(fn):
        try:
            fn()
        except c.ErrorKwr as exc:
            return str(exc)
        return ""

    # Alta 3: duplicados contradictorios, también en --grupos y --volumenes
    for leer in (ve.leer_tabla, ag.leer_volumenes):
        nombre = leer.__name__
        ok("línea 3" in mensaje(lambda: leer(a("keyword,volumen,proveedor\ncafe,100,A\nCAFE,900,B\n"))), f"{nombre}: otro volumen y proveedor se rechaza con la línea")
        ok("línea 3" in mensaje(lambda: leer(a("keyword,volumen\ncafe,100\ncafé,900\n"))), f"{nombre}: otro volumen se rechaza")
        ok("línea 3" in mensaje(lambda: leer(a("keyword,volumen,proveedor\ncafe,100,A\ncafe,100,B\n"))), f"{nombre}: otro proveedor se rechaza")
    ok("línea 3" in mensaje(lambda: ve.leer_tabla(a("keyword,cluster,pilar\ncafe,1,cafe\nCafé,2,otro\n"))), "--grupos con dos mapeos distintos se rechaza")
    t = ve.leer_tabla(a("keyword,volumen,proveedor,intencion\ncafe,,B,\nCafe,100,,informativa\n"))["cafe"]
    ok((t["volumen"], t["proveedor"], t["intencion"]) == ("100", "", "informativa"), "completa huecos sin atribuir el volumen a otro proveedor")
    cd = ["keyword", "volumen", "proveedor"]
    par = [{"keyword": "Cafe", "volumen": "100", "proveedor": "A"}, {"keyword": "café", "volumen": "900", "proveedor": "B"}]
    ok("proveedores distintos" in mensaje(lambda: lim.limpiar(cd, par)), "limpiar no elige entre dos proveedores")
    ok(lim.limpiar(cd, par, proveedor="A")[1][0]["volumen"] == "100", "limpiar con --proveedor resuelve el caso")
    _, limpias, fuera = lim.limpiar(cd, [par[0], {**par[1], "proveedor": "A"}])
    ok("900 de A" in limpias[0]["conflicto"] and "distinto" in fuera[0]["motivo"], "limpiar marca las cifras distintas para que decida una persona")

    # Media: la posición es un entero positivo y única
    for malo in ("1.9", "0", "-1", "1,0", "uno", ""):
        ok("línea 2" in mensaje(lambda: c.leer_serp(a(f'keyword,posicion,url\na,"{malo}",https://x.test/a\n'))), f"posición {malo!r} se rechaza con la línea")
    ok("línea 3" in mensaje(lambda: c.leer_serp(a("keyword,posicion,url\na,1,https://x.test/a\nA,1,https://x.test/b\n"))), "posición repetida se rechaza con la línea")
    s_ = c.leer_serp(a("keyword,posicion,url\na,2,https://x.test/a\na,1,https://www.x.test/a/\n"))["a"]["filas"]
    ok([x["posicion"] for x in s_] == [1, 2], "una URL en dos posiciones conserva las dos (no deja un hueco falso)")

    # Media: CSV mal formado
    for texto, linea, caso in (("keyword,volumen\nuno,10,perdido\n", 2, "columna de más"),
                               ("keyword,volumen\ndos,1\nuno\n", 3, "columna de menos"),
                               ('keyword,volumen\n"uno,10\ndos,20\n', 2, "comillas sin cerrar"),
                               ('keyword,volumen\n"uno"x,10\n', 2, "comillas mal puestas"),
                               ("keyword,volumen,Volumen\nuno,10,20\n", 1, "cabecera repetida")):
        ok(f"línea {linea}" in mensaje(lambda: c.leer_csv(a(texto))), f"{caso}: falla con la línea {linea}")
    ok(c.leer_csv(a('keyword,nota\n"a, b","dos\nlíneas"\npantalla 5",x,\n'))[1][1] == {"keyword": 'pantalla 5"', "nota": "x"}, "comillas válidas, pulgadas y coma final siguen leyéndose")

    # Una salida revisada que ya no se puede leer no se pisa
    ruta = a("keyword,revisado_por\nx,alguien,de más\n", "v.csv")
    ok(error(lambda: ve.tiene_revision(ruta)), "una salida ilegible no se sobrescribe sin --forzar")

    # una lectura escrita a mano en la salida no se pisa
    ruta = a("keyword,lectura_provisional\nx,mirada a mano\n", "l.csv")
    ok(ve.tiene_revision(ruta) and not ve.tiene_revision(ruta, {"x": "mirada a mano"}), "la lectura provisional escrita a mano cuenta como revisión")

    # Media: las parejas sin URL comunes también salen
    cab = "keyword,pais,motor,metodo,localizacion_verificada,posicion,url\n"
    pares_, _ = ag.agrupar(c.leer_serp(a(cab + "a,CO,google,manual,si,1,https://x.test/a\nb,CO,google,manual,si,1,https://z.test/a\n")))
    ok(len(pares_) == 1 and pares_[0]["urls_comunes"] == 0 and pares_[0]["decision"] == "separar", "0 URL comunes aparece como separar")

    # Baja: fórmulas tras salto de línea o espacios
    for x in ("\n=1+1", "\r\n+1", "  =1+1", " \t@x", "\u00a0=1+1", "\ufeff=1", " -cmd", "\ntexto"):
        ok(c.celda_segura(x) == "'" + x, f"queda como texto: {x!r}")
    ok(c.celda_segura("  -5") == "  -5" and c.celda_segura(" hola =") == " hola =", "los números y el texto normal no cambian")
    c.escribir_csv(os.path.join(tmp, "h.csv"), ["keyword", "=x"], [])
    ok(c.leer_csv(os.path.join(tmp, "h.csv"))[0] == ["keyword", "'=x"], "las cabeceras ajenas también se protegen")

print("--- conexión documentada")
with open(os.path.join(AQUI, "..", "references", "keyword-research-free-tools.md"), encoding="utf-8") as doc:
    texto = doc.read()
ok(all(x in texto for x in ("codex mcp add gsc -- npx -y mcp-server-gsc", "-- uvx mcp-search-console",
                            "codex mcp add serpapi --url https://mcp.serpapi.com/mcp --bearer-token-env-var SERPAPI_API_KEY",
                            "codex mcp list")), "GSC y SerpApi tienen pasos para Codex")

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

# QA 2026-12-26: proporcion_domina con tres decimales no se lee como miles
for _v in ("0.625", "0,625", 0.625):
    ok(ve.leer_parametros(None, {**P, "proporcion_domina": _v})["proporcion_domina"] == 0.625, f"proporcion_domina {_v!r} se lee 0.625")
try:
    ve.leer_parametros(None, {**P, "proporcion_domina": "abc"})
    ok(False, "proporcion_domina no numérica falla")
except c.ErrorKwr:
    ok(True, "proporcion_domina no numérica falla")

print("\nRESULTADO:", "TODO CORRECTO" if fallos == 0 else "%d fallo(s)" % fallos)
sys.exit(1 if fallos else 0)
