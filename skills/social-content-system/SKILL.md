---
name: social-content-system
description: "Sistema de contenido para redes sociales que crea comunidad y puede llegar a la venta, para marca personal y para clientes. Usar siempre que pidan estrategia de redes, parrilla o calendario de contenido, ideas de posts, guiones de reels, shorts o TikTok, ganchos (hooks), carruseles, captions, historias, comunidad, vender por redes, medir redes, o convertir un artículo de blog en videos y posts que lleven de vuelta al artículo, aunque no nombren la skill. Cruza lo que la gente busca (seo-content-system) con lo que pregunta y comparte en redes. Ninguna pieza se entrega ni se programa sin pasar por contenido-sin-slop. No publica (eso es buffer-social-post) ni diseña ni edita video: llama a la skill dueña."
---

# Social Content System

> **Versión 0.1.1 · SIN PROBAR entera.** Una sola prueba llegó hasta el texto (con la 0.1.0, sin producir ni publicar); las correcciones de la 0.1.1 no se han probado. Lo marcado **[V]** viene solo de videos de formación y es hipótesis; **[P]** es propuesta propia; lo que se afirma de una plataforma está en [`references/08-fuentes.md`](references/08-fuentes.md) con su fecha.

## Protocolo gui-skills (obligatorio)

Esta skill vive en el repo **gui-skills** y sigue [`shared/protocolo-skill.md`](../../shared/protocolo-skill.md):

1. **Paso 0 — cada vez que uses la skill:** corre `python <repo>/tools/check_update.py --quiet --pull`.
   `ACTUALIZADA n` → díselo al usuario en una línea y **vuelve a leer este `SKILL.md`** antes de seguir;
   `CAMBIOS_LOCALES` → avisa y no actualices; `SIN_RED` / `SIN_CREDENCIAL` → sigue con la copia local y dilo.
   Si avisa de aportes sin publicar, corre `python <repo>/tools/publish_job.py --reintentar` (preaprobado).
   Luego lee `HANDSHAKE.md` y el "Registro de trabajos" de `HANDOFF.md`.
2. **Privacidad:** en el repo los clientes solo se nombran con un código `caso-<tipo>-<NN>`; nunca
   nombres, marcas, dominios, correos, rutas personales ni credenciales. **Aquí además:** comentarios y mensajes
   de la gente se anotan sin nombre ni usuario, y solo en la carpeta del proyecto.
3. **Paso final — obligatorio y preaprobado** (trabajo terminado y aprobado por el usuario; no pidas permiso):
   (1) `python <repo>/tools/log_job.py --skill social-content-system ...` por cada skill que intervino (qué se hizo, qué
   salió bien, qué salió mal, incidencias); (2) actualiza `HANDSHAKE.md` si cambió el estado vivo;
   (3) publica con `python <repo>/tools/publish_job.py --tema <caso-o-tema>` (rama + push + PR; si eres el
   mantenedor, tu aporte se integra solo); (4) dile al usuario el resultado (`PR_CREADO <url>` / `PUBLICADO <url>` /
   `PENDIENTE` / `BLOQUEADO`). Obsidian es opcional: si el usuario lo tiene, registra también allí.

`<repo>` = `repo_path` de `~/.gui-skills/config.json`, o dos carpetas arriba de esta skill.

## Idea base

Cada pieza responde **una pregunta real de una persona** y hace **un solo trabajo**: atraer, conectar o vender. Nadie las ve en orden, así que cada una se entiende sola. El resultado se mide en conversaciones, comunidad y ventas; las vistas solo explican el camino.

## Tres modos

| Modo | Cuándo | Qué se carga |
|---|---|---|
| **Solo redes** | no hay artículo ni web, o no hacen falta | esta skill; `seo-content-system` y sus scripts son un extra opcional y no se cargan para completar campos |
| **Solo SEO** | la persona quiere una página o un artículo | `seo-content-system`; esta no se carga |
| **Unidas** | un artículo da videos y posts, o las preguntas de redes piden un artículo | las dos, con [07-articulo-y-redes.md](references/07-articulo-y-redes.md) |

Ninguna obliga a usar la otra. Si el pedido no lo aclara y ya existe un artículo sobre el tema, proponer «unidas» en una línea y seguir.

## Qué leer según el pedido

| Piden | Leer | Rellenar |
|---|---|---|
| Estrategia, empezar de cero, ritmo, canales | [01-estrategia.md](references/01-estrategia.md) | `templates/estrategia.md`, `templates/calendario.csv` |
| Temas, ideas, qué busca la gente | [02-investigacion-y-busqueda.md](references/02-investigacion-y-busqueda.md) | `templates/ficha-tema.csv` |
| Guion, gancho, portada, primera línea | [03-ganchos.md](references/03-ganchos.md) | `templates/registro-ganchos.csv` |
| Comunidad, comentarios, llevar a la venta | [04-comunidad-y-venta.md](references/04-comunidad-y-venta.md) | |
| Artículo → videos y posts → artículo | [07-articulo-y-redes.md](references/07-articulo-y-redes.md) | `templates/articulo-a-redes.md` |
| Informe, qué funcionó, qué repetir | [06-medicion.md](references/06-medicion.md) | `templates/registro-ganchos.csv` |
| Entregar o programar **cualquier** pieza | [05-puertas-y-conexiones.md](references/05-puertas-y-conexiones.md) | registro de la puerta |

Las plantillas se copian a la carpeta del proyecto; nunca se rellenan dentro de la skill.

## Flujo de una pieza

**Antes de llenar el calendario, inventario** de lo programado, producido y publicado ([01](references/01-estrategia.md), sección 3).

1. **Ficha del tema:** pregunta textual, intención y etapa (clasificación mínima de [02](references/02-investigacion-y-busqueda.md), sección 2), trabajo de la pieza, prueba disponible y destino. Sin pregunta `oída` o `buscada` (sección 6) o sin nada propio que aportar, no hay pieza: la ficha queda `por validar`.
2. **Texto o guion** con el gancho en tres capas.
3. **PUERTA · `contenido-sin-slop`** sobre el texto, antes de gastar en diseño o grabación. Deja registro.
4. **Producción:** `direct-visual-design` (láminas, portada) o `video-editing-ai-agent` (video).
5. **PUERTA otra vez** sobre lo que cambió o se añadió: texto en pantalla, caption, subtítulos, imágenes.
6. **Sí del dueño** sobre la pieza exacta.
7. **`buffer-social-post`** programa, solo si todos los componentes (texto, medios, subtítulos, metadatos) son los que pasaron la puerta.
8. **Medir y devolver:** resultado al registro de ganchos; preguntas nuevas al banco de frases y, si se repiten, a `seo-content-system`.

## Reglas que no se saltan

1. **Ninguna pieza (guion, caption, carrusel, post, historia o correo de una secuencia) se entrega ni se programa sin su fila en el registro de `contenido-sin-slop`.** «Ya lo revisé» sin registro cuenta como no revisado.
2. Volumen de búsqueda de Google **no es** demanda social. Si no hay cifra, se escribe «sin dato».
3. Nada de casos, cifras, testimonios o resultados inventados. Un caso real lleva permiso escrito de quien aparece.
4. Lo que se diga sobre un algoritmo lleva fuente oficial y fecha, o se presenta como hipótesis.
5. No automatizar búsquedas, descargas ni lecturas de las redes: se mira a mano o por la vía oficial de cada plataforma.
6. No publicar ni responder en nombre de nadie sin su orden.
7. Ritmo según las horas reales de la persona. Si falta algo que decir, se publica menos.
8. Un ejemplo, caso o gancho ya publicado o programado no se presenta como nuevo: si se repite a propósito, se anota en `reutiliza` y la pieza responde otra pregunta **[P]**.

## Cuando me llaman

| Quién y cuándo | Recibo | Devuelvo |
|---|---|---|
| `seo-content-system`: artículo publicado | paquete para redes | piezas con gancho propio y enlaces medidos |
| `seo-content-system`: contenido, ganchos o calendario sin página | negocio, audiencia y país | estrategia, fichas y guiones |
| `seo-content-system`: consultas de Search Console de una cuenta de redes | consultas, clics, impresiones y periodo | ganchos o segundas partes |
| `contenido-sin-slop`: la pieza no pasa por falta de algo propio | qué pregunta falla y qué falta | ficha corregida o pieza descartada |
| `buffer-social-post`: piden publicar sin texto ni estrategia | red y tema | texto con su registro |
| `video-aprender`: de un video salen temas | ideas con cita y tiempo | fichas de tema |
| `web-go-high-level-ia`: landing o artículo que sale a redes | URL en vivo, oferta y pregunta | piezas y enlaces medidos |
| `handoff-handshake-ia`: retomar contenido | ficha y registro de la puerta | trabajo retomado |

`video-editing-ai-agent` (video sin gancho) todavía no llama sola: si llega ese pedido, se atiende igual.

## A quién llama

Además de las del flujo: `video-aprender` (modo `estilo`) para aprender de un reel ajeno, `rea-reverse-engineer` para entender una web o un embudo, y `handoff-handshake-ia` para pasar el trabajo a otra IA o persona. Mapa completo, con qué se pasa y qué vuelve: [`shared/conexiones-skills.md`](../../shared/conexiones-skills.md). Si la skill de un cliente ya fija ritmo, reglas o aprobador, manda esa; aquí está el método.
