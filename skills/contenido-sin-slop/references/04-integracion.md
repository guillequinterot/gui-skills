# Cómo conectar la puerta anti-slop

## 1. Con otras skills (quién la llama y cuándo)

| Skill que produce | Momento | Entrega | Recibe | Qué se aplica |
|---|---|---|---|---|
| `seo-content-system` | Modos `write`, `brief`, `on-page`, `programmatic`, `update`, justo antes de «Entregar el paquete SEO» | texto final y fuentes | publicar, reescribir o descartar | Pasos 1 a 3 de la puerta; el detector sobre el texto final. En `programmatic`, la puerta es **por plantilla y por página**: cada página debe tener datos propios (ver «unicidad» de esa skill) |
| `social-content-system` | Sobre el texto y sobre la pieza final | archivos, ficha del tema y fuentes | decisión y fila en el registro; si no pasa, qué pregunta falla y qué falta | Puerta completa y registro por pieza (sección 5) |
| `buffer-social-post` | Antes de crear un borrador o programar | texto exacto, medios y su fila | permiso para seguir o alto | Cotejo de la huella (sección 5) |
| `canva-design` | Antes de entregar una pieza que va a redes o blog | textos e imágenes de la pieza | decisión y fila en el registro | Sección «Imagen» y «Redes» de `03-…`; sección 5 |
| `video-aprender` | Antes de publicar un resumen o guion sacado de un video | texto y marcas de tiempo | decisión y fila en el registro | Sección «Video» de `03-…`; guion revisado contra las fuentes; sección 5 |
| `direct-visual-design` | Antes de entregar imágenes para redes o blog | textos en pantalla, imágenes y procedencia | decisión y registro | Sección «Imagen» y «Redes» de `03-…` |
| `video-editing-ai-agent` | Antes de publicar un video | guion, subtítulos y texto en pantalla | decisión y registro | Sección «Video» de `03-…` |
| Cualquier flujo automático | Antes de **cada** publicación | todos los componentes | publicar, reescribir o descartar | La puerta completa |

La skill que llama sigue mandando en su propio formato; esta solo agrega la puerta y puede decir **«no pasa»**.

## 2. En un flujo de publicación programada (calendario, agentes sin supervisión)

Un flujo sin revisión semanal es donde más se cuela el slop. Condiciones mínimas:

1. **La puerta es un paso del manual del flujo** (RUNBOOK) y bloquea la publicación si falla.
2. **Hay un banco de experiencia aprobado** (casos, cifras y opiniones que la persona firmante autorizó una vez) y un archivo de voz; el agente solo cita de ahí en las partes de experiencia propia.
3. **Registro de revisión humana:** quién revisó, cuándo y qué cambió. Para el primer mes, revisión de todas las piezas; luego, muestreo.
4. **Validación automática de lo objetivo**: enlaces vivos, fuentes citadas, cifras con fuente, restos de chatbot, marcadores de posición, `utm_*`. Se corre `scripts/slop_lint.py` y se trata como **fallo** lo objetivo y como **aviso** lo demás.
5. **Interruptor de pausa** y **límite de volumen** (como máximo una pieza por unidad de tiempo definida).
6. **Descartar es un resultado normal:** si una semana no hay nada propio que decir, no se publica y se avisa; no se rellena.

Ejemplo de conexión en un validador de artículos:

```python
import subprocess, sys
r = subprocess.run([sys.executable, "-I", "<skill>/scripts/slop_lint.py", articulo, "--idioma", "es", "--json"],
                   capture_output=True, text=True, encoding="utf-8")
# r.returncode == 1  -> restos objetivos: bloquear
# r.stdout (JSON)    -> avisos por familia y nivel: mostrar al revisor, no bloquear por sí solos
```

## 3. Registro de revisión humana (plantilla)

```
Pieza: <título o archivo>
Fecha: <AAAA-MM-DD>
Firma/revisión: <persona real>
Propósito para el lector: <una frase>
Sustancia propia añadida: <caso, dato, criterio> (de dónde sale)
Fuentes abiertas y verificadas: <n>  (enlaces comprobados el <fecha>)
Uso de IA: <qué hizo la IA, qué hizo la persona>
Divulgación: <dónde se explica, o «no corresponde»>
Detector: <n restos objetivos, n síntomas por familia> → <qué se corrigió y por qué causa>
Decisión: publicar | reescribir | descartar
```

## 4. Qué registrar para aprender

En el HANDOFF de la skill que produjo la pieza, anotar: qué falló en la puerta, de qué prompt o fuente vino, qué
se añadió y cuántas piezas se descartaron. Una **regla candidata** solo pasa a regla cuando se repite en dos o más
casos o la aprueba la persona responsable (protocolo gui-skills).

## 5. Redes: registro por pieza (obligatorio)

Toda pieza de redes (guion, caption, carrusel, post, historia o correo de una secuencia), la produzca la skill que la produzca
(también las de `canva-design`, `video-aprender`, diseño o video que salen a redes), deja una fila **por pasada** en
`registro-puerta.csv`, en la carpeta del proyecto, nunca en el repo. Encabezados: [`../templates/registro-puerta.csv`](../templates/registro-puerta.csv).

| Columna | Qué se escribe |
|---|---|
| `fecha`, `pieza`, `tipo` | qué pieza es; `pieza` es siempre el mismo identificador |
| `archivo` | **todos** los componentes que se revisaron, en el orden en que se publican, separados por `;` |
| `huella` | huella del conjunto de esos archivos (la calcula `scripts/puerta_huella.py`) |
| `pasada` | `texto` (antes de producir) o `final` (pieza terminada) |
| `para_quien_y_que_resuelve` | una frase; si no sale, no pasa |
| `lo_propio` | caso, dato, prueba o criterio de la marca, y de dónde sale |
| `fuentes_abiertas` | enlaces de los datos y fecha en que se abrieron; `sin datos` si no afirma ninguno |
| `detector` | restos / síntomas (`0/2`), o `no aplica` si no hay texto |
| `que_se_corrigio` | qué cambió y por qué, o qué falta y a quién se le pidió; `nada` también es respuesta |
| `reviso_ia`, `reviso_persona` | quién hizo cada revisión; la persona, con su fecha |
| `decision` | `publicar`, `reescribir`, `descartar` o `pendiente` |
| `semaforo` | color final del documento (`verde`, `amarillo`, `rojo`) y los bloques que no quedaron en verde; `no aplica` si no hay texto |

**Componentes de una pieza:** texto o caption; cada imagen, video o PDF; miniatura o portada; subtítulos; y un archivo
de metadatos con lo demás que sale publicado (título, primer comentario, texto alternativo, enlace, marca de IA). Todo lo
que se publica está en algún archivo de la lista.

```
python <skill>/scripts/puerta_huella.py caption.txt reel.mp4 reel.srt metadatos.txt          # huella que se anota
python <skill>/scripts/puerta_huella.py --registro registro-puerta.csv --pieza reel-1 --pasada final caption.txt reel.mp4 reel.srt metadatos.txt
```

El segundo comando responde `OK` o `NO_PASA` (manda la última fila de la pieza). Con `--programar` exige además la pasada
`final` y `reviso_persona`. Con un solo archivo, la huella es su SHA-256 recortado a 12 caracteres.

1. **Una fila describe un conjunto exacto de archivos.** Si cambia, falta, sobra o cambia de orden uno solo (aunque el
   texto siga igual), la fila ya no vale y se repite la pasada.
2. **La IA puede correr la puerta y proponer la decisión, no hacer de persona.** `reviso_persona` queda vacío hasta que alguien
   lea la pieza; la aprobación escrita del dueño sobre ese archivo cuenta. Sin ese dato puede existir un borrador para revisar,
   pero no se programa ni se publica.
3. **Las piezas de una tanda se leen juntas:** el mismo inicio, cierre o ejemplo repetido se corrige aunque cada una pase sola.
4. **Gancho y contenido coinciden:** lo prometido en la portada o en la primera frase está dentro de la pieza.
5. Las descartadas también quedan anotadas, con el motivo.
6. **Cada pieza tiene su propio juego de archivos:** no se meten dos piezas en un mismo archivo, porque un cambio en una
   invalidaría la huella de la otra. La misma pieza en dos redes es una sola, con todos sus archivos en la misma fila.
7. **`pendiente`: falta un dato o un permiso que solo tiene el dueño.** No se produce ni se programa (el cotejo responde
   `NO_PASA`); cuando llega, se hace otra pasada con su fila. Que nadie la haya leído no es esto: es `reviso_persona` vacío.
8. **Del semáforo a la fila:** la decisión sigue el color del documento
   ([`06-semaforo-por-parrafo.md`](06-semaforo-por-parrafo.md), sección 5). Si lo que impide pasar es un dato del dueño,
   es `pendiente`.
