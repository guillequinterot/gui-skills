---
tags:
  - seo
---

# Keyword research: diagnóstico y descubrimiento

Cuando piden «un keyword research» sin decir para qué, hay dos trabajos distintos. Este archivo fija cómo declararlo y cómo hacer el descubrimiento. El diagnóstico sigue la ruta local o web y [keyword-research-serp-and-competitors.md](keyword-research-serp-and-competitors.md).

Las cifras marcadas **[Propuesta]** salen de una sola ejecución: son un punto de partida, no una regla.

## Antes de empezar: declarar y ofrecer

Si el pedido no dice el alcance, responder en pocas líneas qué se va a hacer y ofrecer:

| Modo | Pregunta que responde | Parte de | Entrega |
|---|---|---|---|
| **Diagnóstico** | ¿Qué ya posiciona y qué mejorar? | Search Console, inventario de URLs | matriz de keywords y mapa de URLs |
| **Descubrimiento** | ¿Qué se busca que todavía no conozco? | compradores, sectores, competidores | temas agrupados para decidir |
| **Ambos** | las dos | primero descubrimiento, luego cruce con lo propio | las dos, separadas |

Decir cuál se hará si no hay respuesta, y qué quedará fuera. Si el pedido ya lo dice («otras búsquedas», «no las que ya sé», «explorar»), es descubrimiento: no preguntar.

El error que evita: en descubrimiento, **no partir de los servicios del sitio ni de Search Console**. Anclan el resultado a lo que ya se conoce.

## Descubrimiento

### 1. Excluir lo conocido

Reunir las keywords, URLs y estudios previos, incluida la [lista de temas vistos](seo-strategy-and-maintenance-cycle.md#lista-de-temas-vistos) (`temas-vistos.csv`) si existe, y usarlos **solo para excluir o marcar**. Con ellos se arma un CSV `keyword,motivo` («ya conocida») para `kwr_limpiar.py --descartes`. `--descartes` acepta un solo archivo: si hay varias listas (lo conocido y `temas-vistos.csv`), se unen antes en un único CSV `keyword,motivo`. El script solo reconoce la misma frase; las variantes triviales se descartan a juicio y se anotan.

### 2. Recorrer los ángulos

Probar los siete y decir cuál no aplica y por qué:

1. **Problemas del comprador**, en sus palabras, no en las del oficio.
2. **Sectores** que compran el servicio: qué busca cada uno.
3. **Entregables y servicios vecinos**, se ofrezcan hoy o no.
4. **Comparaciones y decisiones** previas a contratar o comprar.
5. **IA:** separar quién va a pagar de quién quiere la herramienta gratis.
6. **Herramientas y recursos** que se buscan (calculadoras, listas de chequeo, plantillas, ejemplos): posibles imanes de clientes.
7. **Momentos de negocio** que disparan la compra (lanzar, abrir sede, cambiar de marca, exportar) y ciudades.

Fuentes sin pago y sus límites: [keyword-research-free-tools.md](keyword-research-free-tools.md). A terceros solo van términos genéricos: nunca el nombre, el dominio ni los clientes del dueño. No automatizar buscadores.

### 3. Minar competidores de su liga

- De su tamaño (**[Propuesta]** 15 a 25) y aparte unos pocos grandes, solo para ver su arquitectura (**[Propuesta]** 3 a 5).
- Leer **sitemap, menú y títulos**: servicios, páginas por sector y ciudad, temas de blog, herramientas y plantillas. Respetar `robots.txt`, pocas peticiones, sin iniciar sesión, sin copiar textos.
- Comparar con el sitemap propio y con lo conocido; quedarse con lo que ellos cubren y el dueño no.
- Cada fila lleva la URL donde se vio. Una keyword deducida de un título se marca **inferida**.

### 4. Cruzar en temas

Juntar demanda y competidores en temas (**[Propuesta]** 25 a 40). De cada uno:

| Dato | Cómo se escribe |
|---|---|
| Evidencia de demanda | qué fuentes lo sugirieron y cuántas coinciden; no inventar volumen |
| Competidores que lo cubren | cuántos de la muestra, con URL de ejemplo |
| Quién lo busca | **cliente** posible, **curioso** o **colega** |
| Pieza y esfuerzo | servicio, artículo, herramienta, plantilla o video; bajo, medio o alto |
| Servicio nuevo | sí o no |

Una pregunta redactada a partir de lo leído se marca **formulada**: no es una búsqueda observada.

### 5. Agrupar y decidir

Tres grupos, cada tema con su razón:

- **Atacar pronto:** lo busca un cliente posible, se puede hacer con lo que hay y hay evidencia en más de una fuente.
- **Probar:** prometedor, con evidencia débil o sin saber si el que busca compra.
- **Descartar por ahora:** colegas o curiosos, fuera de alcance, sin evidencia o imposible de sostener.

Pesa más que lo busque un cliente posible que el volumen. **Si un tema exige ofrecer un servicio que hoy no se ofrece, se marca y lo decide el dueño**: la IA no lo da por aprobado.

Antes de repetir una cifra, una ley o un «ya se busca», comprobarlo en la fuente; lo que no se pueda, se marca «sin comprobar».

### 6. Entregar para el dueño

Dos archivos, pensados para alguien que no hace SEO:

**Resumen** (**[Propuesta]** hasta página y media), en este orden:

1. Lo que no se esperaría (los hallazgos que cambian una decisión).
2. Temas para atacar pronto (**[Propuesta]** 10 como máximo), con 3 keywords de ejemplo y la pieza.
3. Qué tiene que decidir el dueño: sectores, servicios nuevos, casos que puede mostrar.
4. Límites: fuentes, país, fecha, qué es inferido o formulado y qué no se verificó.
5. Siguiente paso concreto para validar (mirar la SERP desde el país, pasar los temas por una fuente de volumen).

**Hoja** con tres pestañas: **Temas** (`assets/templates/keyword-exploracion-temas.csv`, ordenada por grupo), **Keywords** (filtrables por tema, intención y sector) y **Competidores**. Sin forma de generar `.xlsx`, entregar CSV en UTF-8 con BOM y decirlo.

En cada prioridad van **país, periodo, fuente y unidad**, y se separa lo observado, la hipótesis y lo que falta decidir. Las impresiones de Search Console son visibilidad propia, no volumen de mercado.

## Después del descubrimiento

La exploración no termina en los tres grupos. Cada grupo pasa al plan según [seo-strategy-and-maintenance-cycle.md](seo-strategy-and-maintenance-cycle.md): decisión del dueño, SERP y volumen, URL, mapa temático, OKR, roadmap y calendario, y la lista de temas vistos para no repetirlos. Los temas aprobados entran al flujo normal: SERP verificada, veredicto, una o dos páginas y brief ([keyword-research-serp-and-competitors.md](keyword-research-serp-and-competitors.md)). Si el pedido fue «ambos», aquí se cruza con lo que ya posiciona.

Cuándo repetirla: [cadencia y disparadores](keyword-research-cadence-and-triggers.md). En un proyecto que empieza, los OKR y el roadmap salen del [onboarding](onboarding-and-initial-audit.md).
