# HANDSHAKE — video-voz

> Estado vivo. Se lee en el Paso 0 antes de actuar y se actualiza cuando algo cambia.
> Si este archivo contradice lo que "sabes" de una herramienta, manda este archivo.

| Campo | Valor |
|---|---|
| Versión | 1.0.0 (scripts en `video-editing-ai-agent` 1.7.0) |
| Última actualización | 2026-12-26 por guille |
| Skill principal / padre | `video-editing-ai-agent` |
| Llama a | `contenido-sin-slop` (guion), `video-editing-ai-agent` (scripts) |
| La llaman | `video-editing-ai-agent` (sola, ante cualquier pieza de video que lo necesite) |

## Herramientas y su estado verificado

Verificado solo en el Windows 11 del mantenedor.

| Herramienta / MCP | Estado | Verificado el | Notas |
|---|---|---|---|
| `audio.cpp` 0.9.9 + Qwen3-TTS (CustomVoice 0.6B, VoiceDesign 1.7B) | verificado (generó las muestras); `voz.py` sin probar | 2026-12-26 | CPU; las muestras no usaron semilla |
| Chatterbox 0.1.7 | verificado (muestras 0.3 y 0.7); trabajador de `voz.py` sin probar | 2026-12-26 | Sin red: segmentador local |
| Kokoro (`voz_local.py`) | verificado | 2026-11-09 / 2026-12-26 | `es-419`; `--align` pasa `es` a Whisper (probado sin audio) |
| ElevenLabs por Magnific | sin probar en este flujo | — | Gasta créditos |

Estados: `verificado` · `falla` · `sin probar`.

## Capacidades confirmadas

- Muestras oídas y ordenadas por el usuario (generadas con los ajustes que `voz.py` reproduce).
- `voz.py --lista / --doctor / --dry-run / --estimar`, verificados sin generar audio.

## Pendientes abiertos

- [ ] Primera narración real con `voz.py` (unión de bloques, semilla, guion largo).
- [ ] Comprobar si una voz diseñada mantiene el timbre entre piezas.
- [ ] Que el usuario ubique las dos de Chatterbox dentro del orden si quiere cambiarlas de sitio.
- [ ] Instalar el enlace de la skill en `~/.claude/skills` (`tools/install.ps1`) tras publicar.

## Límites conocidos

- No oye: la voz la aprueba una persona.
- Qwen y Chatterbox son lentos en CPU (ver tiempos en `SKILL.md`).
- Acento: el que se le pide al modelo; no está verificado de oído salvo por la elección del usuario.

## 2026-12-26 22:30 Bogota - Codex

Cotejo automatico de voz con Whisper disponible, tambien remoto; resultados con diferencias requieren escucha y correccion. Pruebas sinteticas; la escucha humana sigue siendo necesaria. Rama de QA sin publicar.
