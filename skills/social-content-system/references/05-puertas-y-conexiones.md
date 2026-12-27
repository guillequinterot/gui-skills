# Puertas de calidad y conexiones

## 1. Puerta obligatoria: `contenido-sin-slop`

Pasa **toda** pieza de redes: guion, caption, carrusel, post, historia y cada correo o mensaje de una secuencia. También la escrita por una persona. Los criterios, el detector y el formato del registro son de `contenido-sin-slop` (`references/04-integracion.md`, «Redes: registro por pieza»); aquí solo está cuándo se corre.

| Pasada | Cuándo | Qué se revisa |
|---|---|---|
| **Texto** | antes de diseñar, grabar o editar | propósito, algo propio, datos con su fuente abierta, gancho que se cumple |
| **Final** | con la pieza terminada, antes de enseñarla para aprobar | lo que cambió o se añadió: texto en pantalla, subtítulos, imágenes, caption, primer comentario |

**Evidencia:** una fila por pieza y pasada en `registro-puerta.csv`, en la carpeta del proyecto: qué se revisó, qué se encontró, qué se corrigió, quién y con qué decisión. En el calendario, `puerta_texto` y `puerta_final` llevan la decisión y la fecha de esa fila. El detector en verde no basta: no ve si algo es nuevo ni si es cierto.

| Decisión | Qué pasa |
|---|---|
| `publicar` | sigue a aprobación del dueño |
| `reescribir` | vuelve a la ficha: casi siempre falta prueba propia, no estilo |
| `descartar` | se anota el motivo; el hueco del calendario queda libre |
| `pendiente` | falta un dato o permiso del dueño: se le pide, la pieza espera y sale lo que diga `si_no_llega` |

- **Sin fila, no se entrega.** Se dice «pendiente de la puerta».
- **La huella cubre la pieza entera:** texto, cada medio, miniatura, subtítulos y metadatos. Si cambia cualquiera, la pasada se repite aunque el texto siga igual; se coteja con `contenido-sin-slop/scripts/puerta_huella.py`.
- La IA puede correr la puerta y proponer la decisión. Para programar hace falta además que **una persona haya leído la pieza**: su aprobación escrita vale como esa lectura.
- Una tanda se revisa también junta: el mismo inicio, cierre o ejemplo repetido en varias piezas es slop aunque cada una pase sola.

## 2. Las demás puertas

1. **Permisos:** autorización escrita de quien aparece; licencia de música, fotos y fuentes.
2. **Contenido con IA:** qué declarar lo dice `contenido-sin-slop` (`references/03-imagen-video-redes.md`).
3. **Diseño o video:** la revisión de la skill que lo produjo.
4. **Enlace:** abre, lleva a donde dice y tiene sus parámetros ([07](07-articulo-y-redes.md)).
5. **Vigencia:** cifras, precios y fechas siguen siendo ciertos **el día de salida**.
6. **Aprobación del dueño** sobre la pieza exacta. Un encargo o una tarea programada no la sustituyen.

## 3. A quién llamar y qué pasarle

| Necesidad | Skill | Se le entrega | Vuelve |
|---|---|---|---|
| Elegir temas, saber qué se busca (opcional) | `seo-content-system` (exploración) | frases textuales con red, fecha y veces | temas, intención, etapa y evidencia, o «sin dato» |
| Pregunta repetida sin página que la responda | `seo-content-system` | pregunta, veces, redes, respuesta y prueba que funcionó | página nueva, sección o nada |
| 14 o 28 días después de las piezas de un artículo | `seo-content-system` (`update`) | dudas sin resolver, correcciones y llegadas | artículo actualizado o el motivo para no hacerlo |
| Visto bueno del texto y de la pieza | `contenido-sin-slop` | archivos, ficha del tema y fuentes | decisión y fila en el registro |
| Láminas, portada, línea gráfica | `direct-visual-design` | texto aprobado por la puerta, trabajo de la pieza, gancho visual y formato | piezas terminadas |
| Grabar, cortar, subtitular, versiones de arranque | `video-editing-ai-agent` | guion aprobado, las tres capas y medidas | video y versiones de arranque |
| Entender un video de referencia | `video-aprender` (modo `estilo`) | enlace o archivo y qué se quiere aprender | ritmo, gancho y estructura con marca de tiempo |
| Entender una web o un embudo ajeno | `rea-reverse-engineer` | URL pública y la pregunta | ficha de referencia |
| Borrador, programación, límites por red | `buffer-social-post` | texto exacto, medios, canal, hora y fila del registro | borrador o programación con su estado |
| Traspaso del proyecto | `handoff-handshake-ia` | estado, decisiones y pendientes | traspaso con acuse |

Todas las conexiones, incluidas las pendientes: [`shared/conexiones-skills.md`](../../../shared/conexiones-skills.md).

Al volver el trabajo, comprobar que el texto montado en la lámina o el video es **el mismo** que pasó la puerta, y registrar la pasada final con todos los archivos terminados.
