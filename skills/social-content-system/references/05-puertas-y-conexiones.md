# Puertas de calidad y conexiones

## 1. Puerta obligatoria: `contenido-sin-slop`

Pasa **toda** pieza de redes: guion, caption, carrusel, post, historia y cada correo o mensaje de una secuencia. También la escrita por una persona. Los criterios, el detector y el formato del registro son de `contenido-sin-slop` (`references/04-integracion.md`, «Redes: registro por pieza»); aquí solo está cuándo se corre.

| Pasada | Cuándo | Qué se revisa |
|---|---|---|
| **Texto** | antes de diseñar, grabar o editar | propósito, algo propio, datos con su fuente abierta, gancho que se cumple |
| **Final** | con la pieza terminada, antes de enseñarla para aprobar | lo que cambió o se añadió: texto en pantalla, subtítulos, imágenes, caption, primer comentario |

**Evidencia:** una fila por pieza y pasada en `registro-puerta.csv`, en la carpeta del proyecto: qué se revisó, qué se encontró, qué se corrigió, quién y con qué decisión. El detector en verde no basta: no ve si algo es nuevo ni si es cierto.

| Decisión | Qué pasa |
|---|---|
| `publicar` | sigue a aprobación del dueño |
| `reescribir` | vuelve a la ficha: casi siempre falta prueba propia, no estilo |
| `descartar` | se anota el motivo; el hueco del calendario queda libre |

- **Sin fila, no se entrega.** Se dice «pendiente de la puerta».
- **Un cambio de texto después de la puerta la invalida.** El registro guarda la huella del archivo para comprobarlo.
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

| Necesidad | Skill | Se le entrega |
|---|---|---|
| Temas, intención, keywords, artículo | `seo-content-system` | preguntas textuales con red, fecha y veces |
| Visto bueno del texto y de la pieza | `contenido-sin-slop` | archivo, ficha del tema y fuentes |
| Láminas, portada, línea gráfica | `direct-visual-design` | texto aprobado por la puerta, trabajo de la pieza, gancho visual |
| Grabar, cortar, subtitular, versiones de arranque | `video-editing-ai-agent` | guion aprobado y las tres capas |
| Entender un video de referencia | `video-aprender` (modo `estilo`) | enlace y qué se quiere aprender |
| Entender una web o pieza ajena | `rea-reverse-engineer` | la porción concreta y la pregunta |
| Borrador, programación, límites por red | `buffer-social-post` | texto exacto, medios, canal, hora y fila del registro |
| Traspaso del proyecto | `handoff-handshake-ia` | estado, decisiones y pendientes |

Todas las conexiones, incluidas las pendientes: [`shared/conexiones-skills.md`](../../../shared/conexiones-skills.md).

Al volver el trabajo, comprobar que el texto montado en la lámina o el video es **el mismo** que pasó la puerta.
