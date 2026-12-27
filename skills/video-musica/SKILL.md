---
name: video-musica
description: Sub-skill de video-editing-ai-agent para la MÚSICA de un video. Genera música original en local con ACE-Step 1.5 (primera opción) o componiéndola con código propio de Claude (segunda), revisa silencios, cola muda, pico y volumen y los corrige, la ajusta a la duración y a los cortes, y aprende de cada pieza aprobada o rechazada con la cita del usuario. La llama sola video-editing-ai-agent ante cualquier pieza de video que necesite música. Usar ante «música», «pista», «fondo musical», «ponle música», «genera música», «soundtrack», «jingle», «cama sonora».
---

# video-musica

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
   (1) `python <repo>/tools/log_job.py --skill video-musica ...` por cada skill que intervino (qué se hizo, qué
   salió bien, qué salió mal, incidencias); (2) actualiza `HANDSHAKE.md` si cambió el estado vivo;
   (3) publica con `python <repo>/tools/publish_job.py --tema <caso-o-tema>` (rama + push + PR; si eres el
   mantenedor, tu aporte se integra solo); (4) dile al usuario el resultado (`PR_CREADO <url>` / `PUBLICADO <url>` /
   `PENDIENTE` / `BLOQUEADO`). Obsidian es opcional: si el usuario lo tiene, registra también allí.

`<repo>` = `repo_path` de `~/.gui-skills/config.json`, o dos carpetas arriba de esta skill.

Sub-skill de [`video-editing-ai-agent`](../video-editing-ai-agent/SKILL.md). Hermanas: [`video-voz`](../video-voz/SKILL.md) y
[`video-efectos`](../video-efectos/SKILL.md). Scripts en `<repo>/skills/video-editing-ai-agent/scripts/` (aquí `<scripts>`).

## Orden (decisión del usuario, 2026-12-26): «Ace step primero y luego claude se suaran las 2»
1. **ACE-Step 1.5** (modelo local). 2. **Claude** (compuesta y sintetizada con código). **Se usan las dos.**
Cómo aplicarlo: empieza por ACE-Step; como tarda, lanza en segundo plano y entrega además la de Claude para que el usuario compare. Con prisa o sin ACE-Step, va la de Claude y se dice por qué. Si el usuario trae su propia pista, manda la suya.

## Antes de generar: aprender
```bash
python <scripts>/musica.py memoria
```
Lee qué se aprobó y qué se rechazó (con la cita) y parte de ahí. Después de que el usuario opine, **siempre**:
```bash
python <scripts>/musica.py recordar --motor ace|claude --pieza "..." --estado aprobada|rechazada --cita "palabras textuales" --receta "prompt y semilla, o tempo, tono y arreglo"
```
Sin cita no se guarda nada como aprobado o rechazado. La memoria vive en `video-editing-ai-agent/memoria/musica-piezas.jsonl`: sin nombres de clientes ni marcas.

**Antes de generar, mira el equipo remoto:** `python <scripts>/remoto.py comprobar --para musica --motor ace|claude`. Si dice `LISTO`, genera allá (`remoto.py lanzar musica --tema T --motor ace --prompt "..." --duracion 20`, o `--motor claude --pieza calida`), con `--destino <carpeta> --esperar` y en segundo plano: el audio llega solo; si no, aquí y dilo en una línea.

## 1. ACE-Step (audio.cpp 0.9.9, `ace-step-1.5-turbo-q8_0`)
```bash
python <scripts>/musica.py ace --prompt "instrumental <ánimo, instrumentos, tempo>, sin voz" --duracion 20 -o <proyecto>/musica/ace.wav
```
Pide la duración más 5 s, genera **por tramos** con Vulkan, recorta silencios, corta a la duración con fundido, deja −16 LUFS y revisa. `--dry-run` muestra el comando sin generar; `--backend cpu` es la alternativa.

**Medido** (Ryzen 7 3700U, Vega 10, PC ocupado): generar de una vez con Vulkan **falló** (`ErrorDeviceLost`); por tramos (`vae_tile_frames=128`, `overlap=32`) 20 s en ~12 min, ~11 GB de RAM. La pieza quedó **muda los últimos 4,4 s** y con pico **+0,2 dB**.

**Revisar cualquier pista** (también las del usuario):
```bash
python <scripts>/musica.py revisar pista.wav --duracion 20
python <scripts>/musica.py revisar pista.wav --duracion 20 --corregir -o pista_ok.wav   # archivo nuevo
```
Si tras recortar no alcanza la duración pedida, **no la estires ni la rellenes en silencio**: regenera con otra semilla o más `--margen`, o repite compases con `music_edit.py`, y dilo.

## 2. Claude (código propio, sin muestras ni modelos)
```bash
~/.gui-skills/kokoro/venv/Scripts/python <scripts>/musica_claude.py tecnologia --duracion 20 --salida <proyecto>/musica/claude.wav
```
| Pieza de partida | Carácter | Para qué |
|---|---|---|
| `calida` | Re mayor, 102,3 BPM; piano eléctrico, colchón, bajo, cuerda pulsada, campanas; acentos en `--cortes` | marca cercana, reel con tarjetas y logo |
| `tecnologia` | La menor, 120 BPM; bombo, palmada, arpegio, golpe final | producto, empuje |
| `tranquila` | Do mayor, 72 BPM, sin batería, hueco en 2,2 kHz | debajo de una voz (10–14 dB por debajo) |

`--tempo`, `--tono` y `--duracion` la varían. Para algo nuevo, compón otra función en `musica_claude.py` (instrumentos en `musica_sinte.py`) en vez de repetir siempre las tres. Los acentos salen de los cortes reales de la pieza, no de números tecleados de memoria.

## Montar
Sobre el video, con `mezclar.py`: `python <scripts>/mezclar.py --video imagen.mp4 --musica <proyecto>/musica/ace.wav -o pieza.mp4` (con `--voz`, la música baja mientras se habla y sube en los huecos; `--bajo-voz` y `--en-huecos` ajustan cuánto). Para comparar ACE-Step y Claude, dos corridas con salidas distintas.
`audio-mix.md` y `sound-design.md` de la skill de video (rejilla con `beat_grid.py`, corte por compases con `music_edit.py`, carve bajo voz). Al codificar AAC con ffmpeg 9.1 usa `-aac_tns 0` (sin él metió un pico de +3 dB) y mide el MP4 entregado.

## Qué no se puede afirmar
Claude no oye: nunca «suena bien». Derechos: en la de Claude el código y el sonido son propios, pero no se comprobó que una melodía no se parezca a otra; ACE-Step declara pesos MIT, con datos de entrenamiento que no se auditaron.

## Rutas de este PC
`~/.gui-skills/config.json`: `audio_cpp_musica_cli`, `ace_step_model`. La pieza de Claude usa el Python de `~/.gui-skills/kokoro/venv` (numpy, soundfile). **No instales ni descargues nada sin aprobación.**

## Sin probar
`musica.py ace` (el comando se armó con los ajustes medidos, no se ejecutó), `--corregir`, y `musica_claude.py` tras generalizarlo (no se sintetizó nada). `revisar` sí se midió sobre la pieza real de ACE-Step.
