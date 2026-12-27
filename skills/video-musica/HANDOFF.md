# HANDOFF — video-musica

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`.

## 1. Qué es y cuándo se usa

Sub-skill de `video-editing-ai-agent` para la música: ACE-Step en local (1) y composición por código de Claude (2), revisión de silencios y nivel, y memoria de piezas aprobadas o rechazadas. Hermanas: `video-voz`, `video-efectos`.

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh`); no se copia a mano. Sus scripts viven en `../video-editing-ai-agent/scripts/`: se instalan juntas.
- Dependencias (fuera del repo): `audio.cpp` 0.9.9 Vulkan y `ace-step-1.5-turbo-q8_0.gguf` (~6 GB); para la pieza de Claude, un Python con numpy y soundfile (el de Kokoro); ffmpeg. Rutas en `~/.gui-skills/config.json`.

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-12-26 | Música: 1 ACE-Step, 2 Claude; se usan las dos | Usuario («Ace step primero y luego claude se suaran las 2») | |
| 2026-12-26 | La música de Claude va aprobada de momento | Usuario («Ok me gusta lo de la musica») | Se levanta para música la regla de no sintetizar |

## 4. Registro de trabajos

> Una entrada por trabajo terminado o implementado y aprobado. Solo se agregan entradas al final; las
> correcciones van como entrada nueva. Casos solo con código `caso-<tipo>-<NN>`. Formato:
> `templates/entrada-de-trabajo.md`. Se escribe con `tools/log_job.py`.

<!-- registro:inicio -->

### 2026-12-26 · banco-pruebas-audio · guille

- **Qué se hizo:** v1.7: sub-skills video-voz, video-musica y video-efectos; scripts voz.py, musica.py, musica_claude.py y efectos.py; la skill de video las llama sola y pasa por contenido-sin-slop; voz_local en latino y Whisper con es
- **Salió bien:** Orden de voces y de musica reproducido desde scripts y logs; revisar de musica detecta en la pieza real de ACE-Step la cola muda y el pico; 6 pruebas de audio pasan sin generar sonido
- **Salió mal / incidencia:** Por pedido del usuario no se genero audio: voz.py, musica.py ace, --corregir y musica_claude.py quedan sin probar; las muestras de voz no usaron semilla y no se pueden repetir identicas
- **Regla candidata:** ninguna
- **Herramientas:** Claude Code, ffmpeg (solo medir), audio.cpp (solo ayuda), Python

### 2026-12-26 · banco-pruebas-audio-reel · guille

- **Qué se hizo:** Primera corrida de ACE-Step y de la musica de Claude para un video nuevo.
- **Salió bien:** ACE-Step: 350 s para 18 s; la correccion automatica de cola y pico funciono. Ambas sin problemas medibles.
- **Salió mal / incidencia:** musica_claude calida exige 9 cortes y la estructura del reel original. La estimacion de tiempo de ACE (12 min por 20 s) esta desfasada en este equipo. Sin oir.
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
