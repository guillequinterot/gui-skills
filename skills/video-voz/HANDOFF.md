# HANDOFF — video-voz

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`.

## 1. Qué es y cuándo se usa

Sub-skill de `video-editing-ai-agent` para la voz en off: orden de voces aprobado, generación desde guion (`voz.py`) y alineación. Hermanas: `video-musica`, `video-efectos`.

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh`); no se copia a mano. Sus scripts viven en `../video-editing-ai-agent/scripts/`: se instalan juntas.
- Dependencias (ya en el PC del mantenedor, fuera del repo): `audio.cpp` 0.9.9 CPU con los dos modelos Qwen3-TTS, entorno de Chatterbox 0.1.7, Kokoro (`~/.gui-skills/kokoro`), ffmpeg y faster-whisper para alinear. Rutas en `~/.gui-skills/config.json`. ElevenLabs: conector de Magnific.

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-12-26 | Orden de voces: Qwen (narradora, Ryan, Serena, Vivian, colombiana y colombiano) → Chatterbox → Kokoro (Dora, Alex, latino) → ElevenLabs por Magnific. Piper y Kokoro Santa fuera | Usuario | Escuchó las muestras numeradas |
| 2026-12-26 | Kokoro en `es-419` por defecto | Usuario | Seseo latino |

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

- **Qué se hizo:** Primera voz real con la voz 1 (Narradora) y alineacion de subtitulos.
- **Salió bien:** Voz limpia alineada 20 de 20; 189 s de computo para 9,4 s.
- **Salió mal / incidencia:** align usaba el Python base sin faster-whisper y la cache pisaba segundos_de_computo (ambos corregidos en la rama). dry-run muestra una semilla distinta a la real. El SRT no admite desfase.
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-qa-remoto · Codex

- **Qué se hizo:** Cotejo automatico de voz con guion mediante Whisper cuando esta disponible
- **Salió bien:** Las pruebas sinteticas detectan omisiones y texto adicional
- **Salió mal / incidencia:** Transcripcion automatica no reemplaza escucha y cotejo humano
- **Regla candidata:** ninguna
- **Herramientas:** Python y Whisper

### 2026-12-27 · caso-reel-02 · guille

- **Qué se hizo:** Narración con voz Qwen diseñada generada en el equipo remoto; el aviso de Whisper pasa a código 4 con ALERTA-VOZ.txt
- **Salió bien:** El usuario aprobó el video con esa voz sin comentarla; una toma con sílaba de más se resolvió empalmando dos tomas
- **Salió mal / incidencia:** Whisper oye mal el nombre de la marca y levanta aviso aunque la toma sirva: hay que escuchar; la voz no quedó elegida como preferencia
- **Regla candidata:** ninguna
- **Herramientas:** Qwen, Kokoro, Whisper

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
