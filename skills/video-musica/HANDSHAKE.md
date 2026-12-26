# HANDSHAKE — video-musica

> Estado vivo. Se lee en el Paso 0 antes de actuar y se actualiza cuando algo cambia.
> Si este archivo contradice lo que "sabes" de una herramienta, manda este archivo.

| Campo | Valor |
|---|---|
| Versión | 1.0.0 (scripts en `video-editing-ai-agent` 1.7.0) |
| Última actualización | 2026-12-26 por guille |
| Skill principal / padre | `video-editing-ai-agent` |
| Llama a | `video-editing-ai-agent` (scripts, `beat_grid.py`, `music_edit.py`) |
| La llaman | `video-editing-ai-agent` (sola, ante cualquier pieza de video que lo necesite) |

## Herramientas y su estado verificado

Verificado solo en el Windows 11 del mantenedor.

| Herramienta / MCP | Estado | Verificado el | Notas |
|---|---|---|---|
| ACE-Step 1.5 turbo q8_0 en `audio.cpp` 0.9.9 | verificado por tramos; `musica.py ace` sin probar | 2026-12-26 | 20 s en ~12 min; de una vez falla (`ErrorDeviceLost`) |
| `musica.py revisar` | verificado | 2026-12-26 | Sobre la pieza real: cola muda 4,4 s, pico +0,2 dB |
| `musica.py revisar --corregir` | sin probar | — | |
| `musica_claude.py` | sin probar tras generalizarlo | — | Las piezas originales sí se sintetizaron y midieron |

Estados: `verificado` · `falla` · `sin probar`.

## Capacidades confirmadas

- Detectar cola muda, pico y falta de duración.
- Memoria de piezas con cita obligatoria.

## Pendientes abiertos

- [ ] Primera pieza completa con `musica.py ace` y `--corregir`.
- [ ] Sintetizar las tres de Claude desde el repo y compararlas con las aprobadas.
- [ ] Probar el backend CPU de ACE-Step.

## Límites conocidos

- No oye. No se sabe si una pieza emociona o cansa.
- ACE-Step es lento en este PC y la pieza medida salió con cola muda.
- La de Claude es sonido sintético sencillo.
