# Del artículo a redes y de vuelta

Para el modo **unidas**. El artículo profundiza; cada video o post resuelve una parte y abre la puerta al resto. Plantilla: `templates/articulo-a-redes.md`. Sin probar.

```text
artículo publicado → paquete → 3 a 5 piezas con pregunta propia → enlace medido
        ↑                                                             ↓
   actualización  ←  preguntas de comentarios y mensajes  ←  llegadas al artículo
```

## 1. Qué entrega `seo-content-system`

El **paquete para redes** (lo define esa skill en `references/social-search-and-copywriting.md`): URL publicada, pregunta principal e intención, ideas clave con la sección donde están, pruebas con su fuente, lo propio que se puede mostrar y lo que el artículo **no** cubre. Si el artículo ya existía y no hay paquete, se arma leyéndolo **en vivo**, no un borrador.

## 2. Sacar las piezas

1. Listar las **preguntas** que el artículo responde, no sus subtítulos.
2. Elegir de 3 a 5 **[P]** que se entiendan solas y tengan algo que mostrar.
3. Una ficha y un gancho por pieza ([03](03-ganchos.md)). Si dos comparten gancho, sobra una.
4. Repartir el trabajo: la mayoría atrae o conecta. Vende solo si el artículo lleva a una oferta.

**Cada pieza tiene tres partes:**

| Parte | Regla |
|---|---|
| **Lo que deja** | una respuesta completa y útil, aunque nadie toque el enlace |
| **Lo que falta** | algo concreto que el artículo sí tiene: tabla, pasos, comparación, plantilla, caso |
| **El paso** | decir qué encontrará y dónde está el enlace |

- **Bien:** «La diferencia está en la bisagra y en el herraje. Los otros cuatro renglones que cambian el precio están en la guía, con la tabla para comparar».
- **Mal:** «¿Quieres saber por qué cuesta tanto? Link en la bio». No deja nada.
- **Mal:** prometer una plantilla que el artículo no trae.
- **Mal:** leer la introducción del artículo a cámara.

Antes de la puerta, comprobar en el artículo en vivo que lo prometido **está** y en qué sección.

## 3. Dónde se puede poner el enlace

Comprobado el 2026-12-26; cambia a menudo. Nivel de cada fuente en [08-fuentes.md](08-fuentes.md).

| Red | Se puede tocar | No se puede tocar |
|---|---|---|
| **Instagram** | sticker de enlace en historias; enlaces del perfil. En posts y reels, solo el enlace puesto con la función **«Añadir enlace»** (Add link), aparte del pie: cuenta pública elegible (no adolescentes) con Meta One Advanced, Expert o Max, 8, 16 o 24 al mes; pide pie escrito | una URL escrita en el pie: **no prometer que se pueda tocar**, con o sin plan |
| **YouTube** | descripción y comentarios de videos **largos** (con funciones avanzadas activadas); enlaces del perfil del canal; «video relacionado» desde un Short, que lleva a otro video | descripción y comentarios de **Shorts** |
| **LinkedIn** | enlace en el texto del post | |
| **TikTok** | enlace del perfil **solo si esa cuenta tiene el campo** (requisitos **sin verificar**): comprobarlo antes de decirlo en una pieza | URL en el texto: **no verificado** en fuente oficial |
| **Facebook, X** | **sin verificar**: probar con la cuenta | |

Antes de prometer «Añadir enlace», comprobar en la cuenta que la opción aparece, su plan y el cupo que queda; la disponibilidad por país está sin verificar y `buffer_api.py` no envía ese enlace. Si el enlace no se puede tocar, se dice dónde está («en el perfil, primer enlace») y se escribe un título fácil de buscar. La ruta Short → video largo → descripción sirve cuando exista ese video.

## 4. Enlace medido

```text
https://ejemplo.example/precio-cocina/?utm_source=instagram&utm_medium=social&utm_campaign=precio-cocina&utm_content=reel-bisagra
```

| Parámetro | Valor |
|---|---|
| `utm_source` | la red, siempre escrita igual: `instagram`, `youtube`, `linkedin`, `tiktok` |
| `utm_medium` | el que el proyecto ya use; si no hay, `social` (Google Analytics lo agrupa en Organic Social) |
| `utm_campaign` | el artículo, igual en todas las piezas |
| `utm_content` | la pieza o el lugar: `reel-bisagra`, `historia-1`, `perfil` |

**Antes de crear un enlace, mirar cómo están hechos los anteriores.** Si el proyecto ya tiene una convención (p. ej. `social_carrusel`, `social_short`), se respeta y no se mezclan dos: cambiarla parte el histórico. Con un medio distinto de `social`, comprobar en Google Analytics en qué canal caen esas visitas.

Minúsculas, sin tildes ni espacios, y **sin datos personales**. No usar estos parámetros en enlaces internos del sitio. Al pasar el detector de `contenido-sin-slop`, los enlaces propios con `utm_*` se corren con `--ignorar utm`.

## 5. Cuánta gente llegó

- **Google Analytics:** sesiones con esa campaña, separadas por fuente y contenido; después, lectura y acción en la página.
- **El enlace del perfil es compartido:** dice la red y el periodo, no qué reel trajo a la persona. No repartir esas visitas entre piezas a ojo. Para saber de una pieza, usar un lugar con enlace propio: historia, LinkedIn o descripción de video largo.
- **Lo que se pierde:** quien ve la pieza y luego busca el artículo llega como búsqueda o directo. Mirar en Search Console si suben las consultas de marca o del título, sin atribuirlo por completo.
- **Tasa de paso [P]:** llegadas al artículo ÷ vistas de las piezas, por red y siempre con el mismo periodo. Se compara con la propia, no con ajenas.
- Muchas vistas y pocas llegadas no es fallo si la pieza era para atraer. Llegan y se van: la promesa y el artículo no coinciden.

## 6. La vuelta al artículo

A los 14 y a los 28 días **[P]**, reunir preguntas de comentarios y mensajes, sin nombres:

| Lo que pasó | Qué se propone a `seo-content-system` |
|---|---|
| Pregunta repetida que el artículo no responde | sección o pregunta frecuente nueva |
| La responde, pero no se encuentra | subirla o cambiar el subtítulo por las palabras de la gente |
| Duda distinta, con vida propia | tema para exploración, no página inmediata |
| Corrección o dato mejor | verificarlo y actualizar con fecha |
| Una pieza explicó mejor que el artículo | incrustar el video en esa sección |

La decisión de cambiar o publicar la página es de `seo-content-system` y del dueño. Si el artículo cambia, revisar que las piezas programadas sigan siendo ciertas.

## 7. En sentido contrario

Una serie que funcionó en redes **sin** artículo también puede originar uno: se pasa a `seo-content-system` con sus preguntas, sus respuestas y la prueba usada. Esa skill mira si hay búsqueda y si merece página.
