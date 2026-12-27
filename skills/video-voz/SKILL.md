---
name: video-voz
description: Sub-skill de video-editing-ai-agent para la VOZ EN OFF de un video. Genera la narración desde un guion con las voces aprobadas y en su orden (Qwen narradora diseñada, Ryan, Serena, Vivian, colombiana y colombiano; Chatterbox serena o expresiva; Kokoro Dora y Alex en latino; ElevenLabs por Magnific), elige por género si la pieza lo pide, fija la semilla, alinea palabra por palabra y arma el SRT. La llama sola video-editing-ai-agent ante cualquier pieza de video que necesite narración y donde no haya ya alguien hablando. Usar ante «voz en off», «narración», «locución», «ponle voz», «voz colombiana», «voz de mujer/hombre», «lee este guion».
---

# video-voz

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
   (1) `python <repo>/tools/log_job.py --skill video-voz ...` por cada skill que intervino (qué se hizo, qué
   salió bien, qué salió mal, incidencias); (2) actualiza `HANDSHAKE.md` si cambió el estado vivo;
   (3) publica con `python <repo>/tools/publish_job.py --tema <caso-o-tema>` (rama + push + PR; si eres el
   mantenedor, tu aporte se integra solo); (4) dile al usuario el resultado (`PR_CREADO <url>` / `PUBLICADO <url>` /
   `PENDIENTE` / `BLOQUEADO`). Obsidian es opcional: si el usuario lo tiene, registra también allí.

`<repo>` = `repo_path` de `~/.gui-skills/config.json`, o dos carpetas arriba de esta skill.

Sub-skill de [`video-editing-ai-agent`](../video-editing-ai-agent/SKILL.md). Hermanas: [`video-musica`](../video-musica/SKILL.md) y
[`video-efectos`](../video-efectos/SKILL.md). Script: `<repo>/skills/video-editing-ai-agent/scripts/voz.py` (aquí `<scripts>`).

## Cuándo sí y cuándo no
- **Sí:** la pieza tiene guion o necesita contar algo y **nadie habla** en el material.
- **No:** ya hay alguien hablando (compruébalo: `python <scripts>/vad_segments.py video.mp4` y la transcripción), la pieza es solo música y texto por decisión del usuario, o pidió no usar voz. No se pone voz encima de una persona.

## Orden de voces (decisión del usuario, 2026-12-26; 1 = la que más se usa)
| Grupo | Clave | Motor | Género | Ajuste fijo |
|---|---|---|---|---|
| 1 | `narradora` | Qwen VoiceDesign (diseñada) | mujer | descripción exacta en `voz.py` |
| 1 | `ryan` | Qwen CustomVoice | hombre | `atempo=1.3` |
| 1 | `serena` | Qwen CustomVoice | mujer | `atempo=1.15` |
| 1 | `vivian` | Qwen CustomVoice | mujer | `atempo=1.2` |
| 1 | `colombiana` / `colombiano` | Qwen VoiceDesign | mujer / hombre | descripción exacta en `voz.py` |
| 2 | `chatterbox-serena` / `chatterbox-expresiva` | Chatterbox Multilingual | sin declarar | `exaggeration` 0.3 / 0.7, `cfg_weight` 0.5 |
| 3 | `dora` / `alex` | Kokoro `ef_dora` / `em_alex` | mujer / hombre | `es-419` (latino), velocidad 0.95 |
| 4 | `elevenlabs` | ElevenLabs por Magnific | — | **gasta créditos: avisar antes** |

- **Qué voz usar:** la que pida el usuario. Si no pide ninguna, la primera de la lista (`narradora`). Si la pieza pide **mujer u hombre**, la primera de ese género (`narradora` / `ryan`).
- Si el motor de esa voz no está en el PC, **no cambies de voz en silencio**: dilo y propón la siguiente.
- Fuera: Piper y la voz Santa de Kokoro.
- Los `atempo` son los de las muestras que el usuario oyó (Ryan, Serena y Vivian hablaban lento sin él).

## Flujo
1. **Guion** (`story-design.md` §9 y `narracion-y-demos.md` de la skill de video): frases cortas, cifras y palabras en inglés como suenan (`{mostrado|hablado}`), sin direcciones web. Pásalo por [`contenido-sin-slop`](../contenido-sin-slop/SKILL.md) antes de gastar tiempo generando.
2. **Avisa cuánto tarda** (`python <scripts>/voz.py guion.txt --estimar`) y lanza en segundo plano.
3. **Genera:**
```bash
python <scripts>/voz.py guion.txt -o <proyecto>/voz [--voz CLAVE | --genero mujer|hombre] --align
```
   `--lista` muestra el orden; `--doctor` qué hay instalado; `--dry-run` enseña los comandos sin generar nada.
   **Antes, mira el equipo remoto:** `python <scripts>/remoto.py comprobar --para voz --voz CLAVE`. Si dice `LISTO`, genera allá (`remoto.py lanzar voz guion.txt --tema T --voz CLAVE --align --destino <carpeta> --esperar`, en segundo plano: el audio llega solo); si no, aquí y dilo en una línea.
4. **Verifica:** `voz.py` compara con Whisper cuando esta disponible, tambien en remoto. Si advierte omisiones, silencio o palabras adicionales, **no entregues**: escucha, contrasta con el guion y corrige o regenera. Si Whisper falta o falla, una persona escucha y compara todo el guion antes de entregar. Whisper puede equivocarse; revisa tambien la duracion. La advertencia sale con **codigo 4** y queda en `ALERTA-VOZ.txt` junto a `voz.wav`: el audio existe (en remoto tambien llega), solo falta que una persona lo escuche.
5. **Guarda la toma aprobada:** `voz-meta.json` tiene voz y semilla; anótalo en el `video-handoff.md` del proyecto junto con la cita del usuario.
6. **Mezcla** con la imagen (y música y efectos, si van): `python <scripts>/mezclar.py --video imagen.mp4 --voz <proyecto>/voz/voz.wav --voz-desfase 0.35 -o pieza.mp4`. Usa los tiempos por palabra disponibles o estima los tramos por energía; si encuentra un SRT, lo escribe corrido con el mismo desfase. `--palabras` y `--srt` permiten indicar archivos explícitos.

**Tiempo aproximado por minuto de narración** (este PC, CPU, ocupado): Kokoro ~1 min · Qwen ~17 · Chatterbox ~23. Orientativo: las muestras de ~10 s tardaron de 2 a 9 min (Qwen) y de 2,5 a 7 min (Chatterbox).

**ElevenLabs:** antes de generar, avisa que gasta créditos, consulta el saldo (`account_balance`), espera el sí y usa `audio_tts` del conector de Magnific con el guion ya aprobado. Lo que no cambia no se regenera.

## Repetir una voz
- Modelos: `Qwen3-TTS-12Hz-0.6B-CustomVoice`, `Qwen3-TTS-12Hz-1.7B-VoiceDesign` (Apache-2.0) sobre `audio.cpp` 0.9.9 CPU; Chatterbox `chatterbox-tts` 0.1.7, pesos `t3_mtl23ls_v2` (MIT); Kokoro 82M por `kokoro-onnx` 0.6.1 (licencia del modelo sin confirmar).
- **Semilla:** las muestras del 2026-12-26 se generaron **sin semilla** (al azar): no se pueden repetir idénticas. `voz.py` fija una y la guarda desde ahora; repetir = misma carpeta de salida o `--seed N`.
- Una voz **diseñada** se genera en una sola llamada por pieza. **Sin comprobar:** que mantenga el timbre entre piezas distintas, aun con la misma semilla.

## Rutas de este PC
`~/.gui-skills/config.json`: `audio_cpp_voz_cli`, `qwen_customvoice_dir`, `qwen_voicedesign_dir`, `chatterbox_python`, `chatterbox_model_dir`, `chatterbox_pkuseg_dir`, `chatterbox_hf_home`. Kokoro en `~/.gui-skills/kokoro`. **No instales ni descargues nada sin aprobación del usuario.**

## Sin probar
`voz.py` no ha generado audio (solo `--dry-run` y pruebas sin sonido): la unión de bloques, el `atempo` por bloque, el trabajador de Chatterbox, la semilla, los guiones largos en Qwen (límite de tokens) y la alineación desde este script.
