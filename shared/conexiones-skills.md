# Mapa de conexiones entre skills (SEO y redes)

**Fuente única del mapa.** Cada skill enlaza este archivo y escribe solo su lado (cuándo, qué entra, qué sale). Si una conexión cambia, se cambia aquí y en las dos puntas.

**Cómo se usa:** al empezar, buscar en «Cuándo» lo que está pasando y cargar la skill de «A quién». Al terminar una parte, mirar si lo que se tiene en la mano es el «Qué le pasa» de otra fila y ofrecerlo en una línea. Las opcionales se ofrecen, no se imponen; las obligatorias bloquean la entrega.

**Estado:** `hecha` = lo dicen las dos puntas, con su disparador y lo que entra o sale (en `SKILL.md` o en una referencia suya). `pendiente` = falta en una o en las dos; mientras tanto, lo aplica quien coordine el trabajo. «Hecha» no significa probada: ver el `HANDSHAKE.md` de cada skill.

**Tres modos:** solo SEO · solo redes · unidas. Ninguna de las dos skills obliga a usar la otra.

## 1. SEO ↔ redes

| # | Cuándo (disparador) | Quién llama | A quién | Qué le pasa | Qué recibe | Tipo | Estado |
|---|---|---|---|---|---|---|---|
| 1 | Hay un artículo publicado y se quieren videos o posts que lleven a él | `seo-content-system` | `social-content-system` | paquete para redes: URL, pregunta, intención, ideas clave, pruebas, lo que no cubre | piezas con gancho propio, enlaces medidos | opcional | hecha |
| 2 | Piden contenido, ganchos o calendario de redes sin página | `seo-content-system` | `social-content-system` | negocio, audiencia, país | estrategia, fichas, guiones | opcional | hecha |
| 3 | Hay que elegir temas y saber qué se busca | `social-content-system` | `seo-content-system` (exploración) | frases textuales con red, fecha y veces | temas, intención, etapa y evidencia, o «sin dato» | opcional | hecha |
| 4 | Una pregunta se repite en comentarios y no hay página que la responda | `social-content-system` | `seo-content-system` | pregunta, veces, redes, respuesta y prueba que funcionó | decisión: página nueva, sección o nada | opcional | hecha |
| 5 | Pasaron 14 o 28 días de las piezas de un artículo | `social-content-system` | `seo-content-system` (`update`) | dudas que el artículo no resuelve, correcciones, llegadas | artículo actualizado o motivo para no hacerlo | opcional | hecha |
| 6 | Search Console muestra consultas de una cuenta de redes | `seo-content-system` (`measure`) | `social-content-system` | consultas, clics, impresiones, periodo | ganchos o segundas partes con esas palabras | opcional | hecha |

## 2. Puerta de calidad

| # | Cuándo (disparador) | Quién llama | A quién | Qué le pasa | Qué recibe | Tipo | Estado |
|---|---|---|---|---|---|---|---|
| 7 | Hay un guion, caption, carrusel, post o historia, y otra vez con la pieza terminada | `social-content-system` | `contenido-sin-slop` | archivo, ficha del tema, fuentes | decisión y fila en el registro | **obligatoria** | hecha |
| 8 | Se va a entregar o publicar un artículo o página | `seo-content-system` | `contenido-sin-slop` | texto final y fuentes | publicar, reescribir o descartar | **obligatoria** | hecha |
| 9 | La pieza de redes no pasa por falta de algo propio | `contenido-sin-slop` | `social-content-system` | qué pregunta falla y qué falta | ficha corregida o pieza descartada | opcional | hecha |
| 10 | Se va a dejar un borrador para revisar, programar o publicar | `buffer-social-post` | `contenido-sin-slop` | texto exacto y su registro | permiso para seguir o alto | **obligatoria** | hecha |
| 11 | Un diseño de Canva va a redes o blog | `canva-design` | `contenido-sin-slop` | textos e imágenes de la pieza | decisión y registro | **obligatoria** | hecha |
| 12 | Un resumen o guion sacado de un video se va a publicar | `video-aprender` | `contenido-sin-slop` | texto y marcas de tiempo | decisión y registro | **obligatoria** | hecha |
| 13 | Una pieza visual va a redes o blog | `direct-visual-design` | `contenido-sin-slop` | textos en pantalla, imágenes, procedencia | decisión y registro | **obligatoria** | pendiente |
| 14 | Un video se va a publicar | `video-editing-ai-agent` | `contenido-sin-slop` | guion, subtítulos, texto en pantalla | decisión y registro | **obligatoria** | pendiente |

## 3. Producción

| # | Cuándo (disparador) | Quién llama | A quién | Qué le pasa | Qué recibe | Tipo | Estado |
|---|---|---|---|---|---|---|---|
| 15 | El texto pasó la puerta y necesita láminas, portada o imagen | `social-content-system` | `direct-visual-design` | texto aprobado, trabajo de la pieza, gancho visual, formato | piezas terminadas | opcional | pendiente (falta en quien recibe) |
| 16 | Piden un post o carrusel y no hay tema, texto ni gancho | `direct-visual-design` | `social-content-system` | marca, formato, red | texto con su registro | opcional | pendiente |
| 17 | El guion pasó la puerta y hay que grabar, cortar o subtitular | `social-content-system` | `video-editing-ai-agent` | guion, tres capas del gancho, medidas | video y versiones de arranque | opcional | pendiente (falta en quien recibe) |
| 18 | Hay video y falta gancho, caption o motivo para ver | `video-editing-ai-agent` | `social-content-system` | transcripción, mejor momento, red | gancho, caption, qué medir | opcional | pendiente |
| 19 | El entregable se monta en Canva | `direct-visual-design` | `canva-design` | HTML aprobado | diseño editable | **obligatoria** en Canva | hecha |
| 20 | El artículo necesita imagen, láminas o PDF | `seo-content-system` | `direct-visual-design` | texto aprobado, medidas, marca | piezas con `alt` propuesto | opcional | pendiente (falta en quien recibe) |
| 21 | El artículo necesita video | `seo-content-system` | `video-editing-ai-agent` | guion con fuentes | video horizontal y vertical | opcional | pendiente (falta en quien recibe) |
| 22 | El diseño implica textos, metadatos o schema de una página | `direct-visual-design` | `seo-content-system` | página, objetivo | título, metas, H1, schema | opcional | pendiente |

## 4. Entender referencias

| # | Cuándo (disparador) | Quién llama | A quién | Qué le pasa | Qué recibe | Tipo | Estado |
|---|---|---|---|---|---|---|---|
| 23 | Un reel o video de referencia sirve para aprender | `social-content-system` | `video-aprender` (`estilo`) | enlace o archivo y la pregunta | ritmo, gancho y estructura con marca de tiempo | opcional | hecha |
| 24 | De un video salen temas o preguntas para redes | `video-aprender` | `social-content-system` | ideas con cita y tiempo | fichas de tema | opcional | hecha |
| 25 | De un video salen temas para un artículo | `video-aprender` | `seo-content-system` | ideas con cita y tiempo | intención y brief | opcional | hecha |
| 26 | Hay que comprender un video largo | `video-editing-ai-agent` | `video-aprender` | enlace o archivo | informe con evidencia | opcional | hecha |
| 27 | Hay que entender la página de un competidor | `seo-content-system` | `rea-reverse-engineer` | URL y pregunta concreta | ficha de referencia | opcional | hecha |
| 28 | Hay que entender el embudo o la web de una cuenta ajena | `social-content-system` | `rea-reverse-engineer` | URL pública y pregunta | ficha de referencia | opcional | hecha |

## 5. Publicar, web y traspaso

| # | Cuándo (disparador) | Quién llama | A quién | Qué le pasa | Qué recibe | Tipo | Estado |
|---|---|---|---|---|---|---|---|
| 29 | La pieza pasó la puerta y el dueño la aprobó | `social-content-system` | `buffer-social-post` | texto exacto, medios, canal, hora, registro | borrador o programación con su estado | opcional | hecha |
| 30 | Piden publicar y no hay texto, gancho ni estrategia | `buffer-social-post` | `social-content-system` | red y tema | texto con su registro | opcional | hecha |
| 31 | El post de un artículo está listo para salir | `seo-content-system` | `buffer-social-post` | texto, URL medida, registro | borrador o programación | opcional | hecha |
| 32 | Un video terminado se va a publicar | `video-editing-ai-agent` | `buffer-social-post` | MP4 en URL pública, texto, marca de IA | borrador o programación | opcional | pendiente |
| 33 | La página se construye en el constructor de GoHighLevel | `seo-content-system` | `web-go-high-level-ia` | textos, metas, schema, enlaces | página verificada | **obligatoria** en ese constructor | hecha |
| 34 | Una ruta de ese constructor necesita SEO | `web-go-high-level-ia` | `seo-content-system` | ruta y objetivo | título, meta, H1, schema | **obligatoria** | hecha |
| 35 | Una landing o artículo de ese constructor sale a redes | `web-go-high-level-ia` | `social-content-system` | URL en vivo, oferta, pregunta | piezas y enlaces medidos | opcional | hecha |
| 36 | El trabajo pasa a otra IA o persona | `social-content-system`, `seo-content-system` | `handoff-handshake-ia` | estado, decisiones, pendientes | traspaso con acuse | opcional | hecha |
| 37 | Se retoma un proyecto de contenido | `handoff-handshake-ia` | la skill dueña del siguiente paso | ficha y registro de la puerta | trabajo retomado | opcional | hecha |

## 6. Fuera de la tabla

- **Skills locales de clientes** (fuera del repo): guardan ritmo, reglas y aprobador. Usan `social-content-system` como método y cumplen la fila 7.
- **`seo-content-system-web-hosted`** se genera desde `seo-content-system`. No puede llamar a otras skills: lleva dentro el resumen del paquete para redes.
- **`design-illustrator`, `design-logo-vector` y `design-system-ia`** dependen de `direct-visual-design`; no se conectan solas con SEO ni con redes.

## 7. Cambiar el mapa

1. Editar la fila aquí y la instrucción en las dos puntas, en el mismo cambio.
2. Pasar de `pendiente` a `hecha` solo cuando existan las dos.
3. Si una skill nueva toca SEO o redes, añadir sus filas en los dos sentidos.
