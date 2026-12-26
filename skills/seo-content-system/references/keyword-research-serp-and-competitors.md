---
tags:
  - seo
---

# Keyword research: SERP y competidores

Procedimientos para pasar de una semilla a una decisión por keyword. Complementa [keyword-research-and-query-mapping.md](keyword-research-and-query-mapping.md) (clústeres, mapa y canibalización). Con qué herramientas hacerlo sin pagar: [keyword-research-free-tools.md](keyword-research-free-tools.md).

## Índice

- De dónde sale y qué es propuesta nuestra
- Parámetros del proyecto
- 1. Encuadrar y sembrar
- 2. Expandir
- 3. Minar lo propio
- 4. Minar competidores
- 5. Limpiar
- 6. Leer la SERP
- 7. Veredicto por keyword
- 8. Una página o dos
- 9. Priorizar
- 10. Tendencia y estacionalidad
- 11. Brief y enlaces
- Qué no se puede hacer sin pago
- Flujo con los scripts

## De dónde sale y qué es propuesta nuestra

Contrastado el 2026-12-26 a partir de siete videos. Se citan como `V3 12:10` (video y minuto). Varios venden la herramienta que enseñan: sirven para el método, no como prueba de resultados. No se repitió ningún estudio de los videos.

| Ref. | Autor y año | URL |
|---|---|---|
| V1 | Sergio Canales SEO, 2025 (afiliado de SE Ranking) | https://www.youtube.com/watch?v=rhrygGBjtnY |
| V2 | Ahrefs ES, 2026 (fabricante) | https://www.youtube.com/watch?v=MUNyKiPgFbs |
| V3 | Ahrefs, 2026 (fabricante) | https://www.youtube.com/watch?v=3n-24cTaE0Y |
| V4 | Rank Math SEO, 2024 | https://www.youtube.com/watch?v=dE2kDNV0eTc |
| V5 | A Vista de Click, 2023 | https://www.youtube.com/watch?v=5y6l295VsCk |
| V6 | Cyberclick, 2026 | https://www.youtube.com/watch?v=e2gbBl1f3Y4 |
| V7 | Maleja Persa, 2026 | https://www.youtube.com/watch?v=nRHx__4VSA0 |

**[Propuesta]** marca lo que añadimos nosotros y no sale de las fuentes. Ningún umbral de esta página es una regla de Google ni un valor universal.

## Parámetros del proyecto

Se guardan en la configuración del proyecto (JSON para `scripts/kwr_veredicto.py`). **Un parámetro vacío no filtra ni descarta.** La columna «partida» es solo un punto para discutir con el responsable; las cifras de los videos se contradicen entre sí.

| Parámetro | Para qué | Partida y origen |
|---|---|---|
| `tipo_sitio` | contenido, tienda o servicios | obligatorio |
| `autoridad_max_debil` + `metrica` | decidir si hay un hueco ganable | la del propio sitio; topes vistos: DR 30 (V2 10:55), DR 15 (V1 31:44), DA 40 (V4 03:42) |
| `top_n_debil` | cuántas posiciones mirar buscando el débil (1 a 10) | 5 |
| `proporcion_domina` | parte del top 10 con la que un tipo «domina» | **[Propuesta]** 0,6 |
| `saltar_sin_editorial` | si/no: saltar cuando no posiciona nada editorial (sitio de contenido) | vacío; el criterio es de V3 12:10 |
| `urls_comunes_unir` | desde cuántas URL comunes es una sola página | 3 (la skill usa 3 o 4) |
| `urls_comunes_separar` | hasta cuántas son dos páginas | **[Propuesta]** 1 |
| `volumen_min` | descartar demanda muy baja (opcional) | vacío; los videos usan 100 y 500 |
| `motor` | buscador que estudia el proyecto | `google` |

DR y DA son métricas de proveedores distintos: no se comparan ni se convierten.

## 1. Encuadrar y sembrar

Si el pedido no dice si quiere mejorar lo que ya posiciona o descubrir búsquedas nuevas, declararlo y ofrecerlo antes: [keyword-research-exploration.md](keyword-research-exploration.md).

1. Decir qué estudio es: sitio nuevo, sitio existente o una sola intención (V1 01:31).
2. Por perfil de comprador: dolor, motivación, cómo se monetiza y si es viable atenderlo (V1 17:25–21:29). Preguntar qué acción deja dinero.
3. Semillas: preguntar al dueño del negocio; pedir a la IA una decena sin casi-duplicados y marcarlas como hipótesis; subir a términos anchos las demasiado específicas; sacar otras de menús y páginas de competidores (V1 22:00–23:02, 28:10–29:11; V3 08:14–09:53).
4. Comprobación: una semilla que casi no genera ideas es una consulta, no una semilla.

## 2. Expandir

1. Modificadores **antes y después** de la semilla: qué, cómo, cuánto, para, precio, cerca de mí, vs (V1 35:49–36:51). Los que dejan la frase abierta («landing page para», «cómo landing page») no son consultas: son **prefijos** para teclear en el autocompletado.
2. Semilla + a, b, c… (V4 07:59–08:31).
3. «Otras preguntas» y búsquedas relacionadas de la SERP (V1 36:51; V5 19:31).
4. Consultas en ascenso de Trends (V6 04:06).
5. Guardar cada fila con su fuente y fecha. Una consulta generada no tiene demanda hasta que una fuente lo diga.

`scripts/kwr_expandir.py` arma los puntos 1 y 2 sin consultar ningún buscador. Por defecto solo da frases completas; con `--prefijos` añade las abiertas y semilla + letra, marcadas `uso=prefijo`. Para frases naturales por idioma y tipo de semilla, plantillas revisadas por una persona (`plantilla:cómo elegir {semilla}` en `--modificadores`). El autocompletado se mira a mano en el navegador: automatizarlo no está permitido (ver la referencia de herramientas).

## 3. Minar lo propio

1. En Search Console, por página, consultas ordenadas por impresiones.
2. Muchas impresiones y pocos clics: optimizar; si la intención es otra, página nueva (V4 19:33–20:05).
3. Comparar periodos equivalentes y sacar las consultas que **bajaron de posición**; revisar qué preguntas y temas faltan en la página (V2 02:42–03:48 lo hace con Ahrefs; **[Propuesta]** hacerlo con Search Console).

## 4. Minar competidores

1. Separar **los grandes** (se estudia su arquitectura) de **los de tu liga** (se disputa su tráfico) (V1 26:38–27:40).
2. Buscar en la SERP uno débil, ver quién compite con él y repetir desde ahí; quitar gigantes (V1 32:15–33:46).
3. Sacar sus páginas principales y lo que cubren y tú no, sin nombres de marca ajenos (V1 29:11; V2 04:20–05:25). Sin herramienta de pago: **[Propuesta]** comparar sitemaps, menús y títulos; esto no ve las keywords que no están en un título.
4. Sus keywords de pago ordenadas por coste por clic son una **hipótesis** de valor comercial, no una prueba (V2 05:25–06:32).
5. Con varios competidores, pesar más al que aparece con contenido editorial y en mejores posiciones (V3 23:10).

## 5. Limpiar

1. Minúsculas antes de consultar: hay herramientas que dan cifras distintas según las mayúsculas (V4 13:20).
2. Juzgar **la relevancia keyword por keyword** para quitar homónimos y fuera de tema, **guardando lo descartado y el motivo** (V3 14:46–16:24). Un filtro de IA que borra en silencio no vale.
3. Quitar marcas de competidores (V2 04:52).
4. **Una sola fuente de volumen por estudio** (V1 16:23–16:54). Las otras se anotan aparte; no se mezclan al ordenar.
5. **Duplicados que se contradicen.** Si la misma keyword llega con volumen de proveedores distintos, `kwr_limpiar.py` se detiene; con el mismo proveedor y cifras distintas, la marca en la columna `conflicto` para que alguien decida. Los demás scripts rechazan con su número de línea una entrada que repite la keyword con datos distintos.
6. **No sumar variantes.** La ayuda de Google Ads define el promedio de búsquedas de Keyword Planner como el de la keyword **y sus variantes cercanas** ([ayuda 3022575](https://support.google.com/google-ads/answer/3022575), comprobado el 2026-12-26): sumarlas puede contar doble.

7. **Métricas de Search Console** (clics, impresiones, CTR, posición): al deduplicar no se pierde ninguna. Las variantes solo se suman si son de la misma propiedad, periodo, país y dimensiones, y entonces se recalculan el CTR y la posición ponderada por impresiones. Lo dicen las columnas (`propiedad` y `desde`/`hasta` o `periodo`, como las del extractor) o se declara con `--misma-exportacion`. Si no consta o las filas se solapan, quedan todas, con el motivo en `gsc_nota`. Las impresiones son visibilidad propia, no volumen de mercado.

`scripts/kwr_limpiar.py` aplica 1, 3, 4, 5, 6 y 7, y guarda el juicio del punto 2 (`--descartes`).

## 6. Leer la SERP

1. Buscar con país e idioma correctos, en incógnito o desde una ubicación simulada. Anotar fecha.
2. Anotar elementos: resumen con IA, videos, preguntas, mapa, compras.
3. Clasificar cada resultado del top 10: `editorial`, `categoria`, `producto`, `fabricante`, `servicio` (página donde un proveedor ofrece su trabajo), `video`, `comunidad`, `referencia`, `medio` (gran medio), `agregador`, `herramienta`, `otro`; y marcar si es de marca o navegacional. `servicio` no se cuenta como «SERP transaccional» (producto, categoría, fabricante): lo pesa quien revisa.
4. Anotar la autoridad de cada uno **con el nombre de la métrica**.
5. Deducir el formato que pide: listado, guía, tienda, curso, video, herramienta gratis.

6. **Declarar la procedencia** de cada fila: `motor` (google…), `metodo` (manual_incognito, conector, api, exportacion, buscador_asistente…), `pais` y `localizacion_verificada` (`si` solo si la SERP se vio desde ese país o la herramienta la simuló y lo confirma).

**Una SERP aproximada no es un ranking.** Sin esas cuatro columnas, o con otro motor (el buscador de un asistente, por ejemplo), los scripts la tratan como pista: el veredicto queda en `quiza` sin posiciones, formato ni autoridad, y no se agrupa (`sin_verificar`; las parejas salen como `pista_sin_verificar`). No marcar `si` para pasar el filtro.

Fuente: V1 39:55–45:30; V3 10:30, 13:42, 14:30; V4 02:38; V5 13:52–16:59; el punto 6 es **[Propuesta]**. Plantilla: `assets/templates/keyword-serp.csv`. Los datos llegan de una exportación, un conector autorizado o captura manual; a mano es práctico solo para las finalistas.

## 7. Veredicto por keyword

Cuatro estados, siempre con la razón escrita (V3 10:58, 15:50):

| Veredicto | Cuándo |
|---|---|
| `ir` | hay al menos un resultado débil en las primeras posiciones y ninguna razón para saltar |
| `quiza` | no hay razón para saltar, pero tampoco hueco claro, o faltan datos (la razón dice cuáles) |
| `saltar` | se cumple una razón de la lista |
| `sin_serp` | no se capturaron resultados: no se juzga |

Razones para saltar en un **sitio de contenido** (V3 12:10): SERP de marca o navegacional; dominan grandes medios o agregadores; no posiciona nada editorial; SERP transaccional; dominan Reddit o Quora. **[Propuesta]** En tienda o servicios, «transaccional» y «sin editorial» no descartan.

Cada razón se aplica solo si su parámetro está configurado: `proporcion_domina` (dominancias), `saltar_sin_editorial` (ausencia editorial) y `volumen_min`. Sin él, el script la deja como «señal sin filtrar».

**[Propuesta] Con datos parciales el veredicto no pasa de `quiza`** y la razón dice qué falta. Para afirmar que un tipo domina o que no hay nada editorial hacen falta las posiciones 1 a 10 clasificadas; para `ir`, las posiciones 1 a `top_n_debil` (y las diez, si hay reglas sobre el top 10); con `volumen_min`, un volumen sin conflicto. El descarte por volumen bajo el mínimo no depende de la SERP. Si Google muestra menos de diez resultados, decide una persona.

- La ganancia rápida se decide mirando la SERP (quién está y qué tan bueno es), no solo la dificultad que da una herramienta (V3 12:30).
- **[Propuesta]** Sin umbral de autoridad configurado, o sin el dato, el resultado es `quiza`, nunca `ir`. Una página de marca no cuenta como resultado débil.
- **El veredicto automático lo revisa una persona.** En V3 la primera versión recomendaba una keyword de marca ajena (V3 11:32–12:06).

- Sin umbral o sin SERP fiable el script da muchos `quiza`; es lo esperado. La lectura de una persona o de la IA va en `lectura_provisional` (y quién revisa en `revisado_por`), nunca en `veredicto`: no se convierte en `ir` ni rellena autoridad. `evidencia` y `limitaciones` las arma el script.

Plantilla: `assets/templates/keyword-veredicto.csv`. Script: `scripts/kwr_veredicto.py`; no pisa una salida con revisión o lectura escrita a mano.

## 8. Una página o dos

1. Comparar el top 10 de las dos keywords (V1 06:37–08:40, 41:55; V2 13:39).
2. Muy parecidos: una página. Muy distintos: dos. Intermedio: **lo decide una persona** (V2 14:13). Las puntuaciones de similitud de una herramienta (V2 14:21) no equivalen a un número de URL.
3. **Falsa long tail:** una frase más larga con la misma SERP no es más fácil ni merece URL propia (V1 06:37). El largo de una keyword no mide su dificultad.
4. Pilar: la de más volumen **entre las más genéricas**; la IA puede nombrar el grupo, pero no elegir por largo ni por volumen solo (V3 12:06–12:30).
5. **[Propuesta]** Comparar cada keyword contra el pilar y no en cadena: si A se parece a B y B a C, pero A y C no, no van juntas. El script toma como más genérico el término con menos palabras con significado y, a igualdad, el de más volumen; `--pilares` impone los que decida una persona.

Script: `scripts/kwr_serp_agrupar.py`. El archivo `--pares` trae todas las parejas, también las de 0 URL comunes. Con una SERP incompleta avisa: un «separar» puede deberse a lo que no se capturó.

## 9. Priorizar

Dos vistas opcionales. Ninguna sustituye la puntuación explicable de [keyword-research-and-query-mapping.md](keyword-research-and-query-mapping.md).

- **Viabilidad rápida:** competencia × visibilidad × rentabilidad, cada una de 1 a 3, siendo 3 lo favorable (competencia baja = 3) (V1 48:25–48:34; método de terceros). Plantilla: `assets/templates/keyword-viabilidad.csv`.
- **Tamaño de la oportunidad:** volumen × intención × dificultad por clúster (V3 03:11), con tráfico potencial si una herramienta lo da (V2 12:29).

Mostrar **«mercado grande» y «ganable» por separado**: en V3 el orden cambiaba al mirar la SERP (V3 13:10).

**Al entregar al dueño**, cada prioridad lleva:

| País | Periodo | Fuente | Unidad | Estado |
|---|---|---|---|---|
| de dónde es el dato | fechas | herramienta o archivo | impresiones propias, búsquedas/mes, índice, fuentes que coinciden… | **observado**, **hipótesis** o **decisión pendiente** |

No ordenar juntas unidades distintas. Las impresiones de Search Console no son volumen de mercado, y las de otros países no son demanda del país del estudio.

## 10. Tendencia y estacionalidad

1. Fijar lugar, periodo y tipo de búsqueda: web, imágenes, noticias, Shopping o YouTube (V6 01:35–02:36).
2. Comparar sinónimos y usar el dominante (V6 03:36; V5 18:31).
3. Marcar lo estacional y publicar antes de la subida (V6 05:07–05:39).
4. El dato de Trends es un **índice relativo**, nunca volumen (V6 00:31).

## 11. Brief y enlaces

- Brief **solo para las aprobadas**, con la composición de la SERP, las debilidades del top 10, el veredicto, el formato, entidades, preguntas, enlaces con ancla y motivo, fuentes y diferenciador (V3 16:57–19:35). Plantilla: `assets/templates/content-brief.md`.
- Cada página de apoyo enlaza al pilar y a las hermanas que aporten (V3 19:35).
- Considerar **herramientas gratis** (calculadoras, analizadores) y video como tipos de página, no solo artículos (V3 13:42, 14:30). Si el negocio vende en redes, mirar primero en qué plataforma se busca (V6 02:36; V7 21:32).
- **Nada inventado:** el brief automático de V3 afirmó una revisión experta que no existía (V3 24:03) y pidió pruebas que nadie hizo (V3 17:10).

## Qué no se puede hacer sin pago

Con lo visto en los videos, sin una herramienta de pago no hay sustituto para el **tráfico potencial**, la **brecha completa de competidores** ni sus **keywords de pago**. Keyword Planner con «empezar con un sitio web» propone ideas **según el contenido del sitio**, no las keywords por las que ese sitio posiciona ([ayuda 7337243](https://support.google.com/google-ads/answer/7337243), comprobado el 2026-12-26). Declararlo en el entregable en vez de estimarlo.

## Flujo con los scripts

Solo biblioteca estándar; no consultan buscadores. Los archivos van en la carpeta del proyecto, nunca en el repo. Ejemplo completo con datos inventados en `assets/examples/kwr/`.

```bash
python scripts/kwr_expandir.py "semilla" --salida consultas.csv
python scripts/kwr_limpiar.py crudo.csv --proveedor keyword-planner --salida limpio.csv --descartadas descartadas.csv
python scripts/kwr_serp_agrupar.py keyword-serp.csv --volumenes limpio.csv --grupos grupos.csv --pares pares.csv
python scripts/kwr_veredicto.py keyword-serp.csv --config proyecto.json --keywords limpio.csv --grupos grupos.csv --salida keyword-veredicto.csv
```

Los CSV de entrada van en UTF-8 con la cabecera en la primera línea; una exportación con líneas previas u otra codificación hay que volver a guardarla. Se detienen con el número de línea las filas con columnas de más o de menos, las comillas mal cerradas, las cabeceras repetidas y, en la SERP, una posición repetida o que no sea un entero desde 1. Antes de usar los veredictos en un proyecto, compararlos con los de una persona sobre una muestra pequeña: **no se han probado todavía con un proyecto real**.
