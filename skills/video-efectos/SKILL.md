---
name: video-efectos
description: Sub-skill de video-editing-ai-agent para los EFECTOS DE SONIDO de un video. Decide qué imagen merece sonido, elige de la biblioteca local de 109 efectos CC0 variando la toma, los coloca sobre sus cues, mide la sincronía y entrega los créditos. La llama sola video-editing-ai-agent ante cualquier pieza de video con motion, tarjetas, clics, transiciones o revelados. Usar ante «efectos de sonido», «sfx», «whoosh», «pop», «sonido de clic», «sonoriza», «diseño sonoro».
---

# video-efectos

## Protocolo gui-skills (obligatorio)

Esta skill vive en el repo **gui-skills** y sigue [`shared/protocolo-skill.md`](../../shared/protocolo-skill.md):

1. **Paso 0 — cada vez que uses la skill:** corre `python <repo>/tools/check_update.py --quiet --pull`.
   `ACTUALIZADA n` → díselo al usuario en una línea y **vuelve a leer este `SKILL.md`** antes de seguir;
   `CAMBIOS_LOCALES` → avisa y no actualices; `SIN_RED` / `SIN_CREDENCIAL` → sigue con la copia local y dilo.
   Si avisa de aportes sin publicar, corre `python <repo>/tools/publish_job.py --reintentar` (preaprobado).
   Luego lee `HANDSHAKE.md` y el "Registro de trabajos" de `HANDOFF.md`.
2. **Privacidad:** en el repo los clientes solo se nombran con un código `caso-<tipo>-<NN>`; nunca
   nombres, marcas, dominios, correos, rutas personales ni credenciales.
3. **Paso final — obligatorio y preaprobado** (trabajo terminado y aprobado por el usuario; no pidas permiso):
   (1) `python <repo>/tools/log_job.py --skill video-efectos ...` por cada skill que intervino (qué se hizo, qué
   salió bien, qué salió mal, incidencias); (2) actualiza `HANDSHAKE.md` si cambió el estado vivo;
   (3) publica con `python <repo>/tools/publish_job.py --tema <caso-o-tema>` (rama + push + PR; si eres el
   mantenedor, tu aporte se integra solo); (4) dile al usuario el resultado (`PR_CREADO <url>` / `PUBLICADO <url>` /
   `PENDIENTE` / `BLOQUEADO`). Obsidian es opcional: si el usuario lo tiene, registra también allí.

`<repo>` = `repo_path` de `~/.gui-skills/config.json`, o dos carpetas arriba de esta skill.

Sub-skill de [`video-editing-ai-agent`](../video-editing-ai-agent/SKILL.md). Hermanas: [`video-voz`](../video-voz/SKILL.md) y
[`video-musica`](../video-musica/SKILL.md). Script: `<repo>/skills/video-editing-ai-agent/scripts/efectos.py` (aquí `<scripts>`).

## La biblioteca
`video-editing-ai-agent/assets/sfx-cc0/`: 109 sonidos CC0 (ambience, click, ding, glitch, impact, pop, riser, tick, transition, typing, ui-blip, whoosh) con `manifest.json` y licencias. Todo local; no se descarga ni se genera nada.

## Flujo
1. **Qué merece sonido y dónde:** la gramática imagen → sonido, offsets, densidad y «cheap tells» están en [`sound-design.md`](../video-editing-ai-agent/references/sound-design.md). En corto: no todo corte lleva whoosh; cursor y scroll, nada; un impacto héroe como máximo.
2. **Cues** calculados desde el código o el plan de la imagen (no tecleados): `[{"t": 2.0, "type": "appear", "id": "..."}]`.
3. **Elegir:**
```bash
python <scripts>/efectos.py elegir --cues cues.json -o efectos.json --credits CREDITS.txt
```
   Varía la toma y nunca repite la misma muestra dos veces seguidas en una categoría; otra `--seed` da otra selección. `efectos.py lista --categoria pop` para escoger a mano.
4. **Colocar y mezclar:** `python <scripts>/mezclar.py --video imagen.mp4 --efectos efectos.json --cues cues.json [--voz …] [--musica …] -o pieza.mp4`. El cue manda sobre el instante; `--efectos-db` sube o baja todos. Comprueba en la sincronía y el informe que no queden tapados. Si la pieza se monta en otro motor, cada efecto 3–10 dB sobre la cama de música.
5. **Medir:** `python <scripts>/sync_audit.py pieza.mp4 --cues cues.json` y entregar los 5 instantes para escuchar con audífonos. Claude no oye.

## Ampliar la biblioteca
**Candidato, PENDIENTE de aprobación — no descargar:** `wyzowl/sfx-kit` (CC0, 320 efectos, 67,5 MB, versión `92780e7ab0cd`). Primero una muestra de 10 (2,1 MB) para que el usuario la oiga: `whooshes/whoosh-fast-hard`, `swipes/swipe-fast-firm`, `risers-and-fallers/riser-1s-soft`, `impacts/impact-deep-firm`, `pops/pop-large-bubble`, `interface/click-button-firm`, `keyboard/keyboard-letter-firm`, `foley/foley-card-slide`, `notifications/notification-alert-clear`, `logo-stings/sting-airy-long` (todos `.wav` bajo `sounds/`). Sus sonidos están **sintetizados con código** según su README: por eso se oyen antes (la skill no usa efectos sintéticos como estándar). Aportaría 127 sonidos de categorías que hoy no hay (escritura, firmas de logo, foley, mecánicos, datos…).

**Descartados** (análisis del 2026-12-26, sin descargar ni oír):
| Fuente | Por qué no |
|---|---|
| `premierecopilot/sound-effects-library` | Ninguna licencia para los sonidos (MIT solo para los scripts); generados con IA |
| `Robj1925/free-sfx-library` entero | Procedencia mezclada (13 fuentes, parte sin aviso propio), música y voces de videojuego; 2 GB |
| `cportka/8bit-sfx` | Estilo retro de videojuego; solo si piden ese estilo |
| `kanaworksai-hue/audio-studio-mcp` | Pide GPU NVIDIA de 8 GB o Mac, token de Hugging Face y registro para uso comercial |
| `Barty-Bart/motion-graphics` | Nada nuevo: sus 109 son los que ya están |

## Licencias
CC0 declarado por el autor de la biblioteca; no se re-verificó sonido por sonido. Para un anuncio o TV, abre la página de cada sonido (`CREDITS.txt` la trae).

## Sin probar
Ningún efecto se ha oído desde aquí; `efectos.py` elige y da créditos; quien mezcla es `mezclar.py`; no se ha usado todavía en una pieza real.
