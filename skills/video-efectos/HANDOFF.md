# HANDOFF — video-efectos

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`.

## 1. Qué es y cuándo se usa

Sub-skill de `video-editing-ai-agent` para los efectos de sonido: elegir de la biblioteca CC0 local, colocar y medir sincronía. Hermanas: `video-voz`, `video-musica`.

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh`); no se copia a mano. Sus scripts viven en `../video-editing-ai-agent/scripts/`: se instalan juntas.
- Solo Python y la biblioteca `video-editing-ai-agent/assets/sfx-cc0/` (incluida en el repo).

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-11-08 | Biblioteca CC0 de 109 efectos dentro de la skill de video | Usuario | |
| 2026-12-26 | `wyzowl/sfx-kit` queda como candidato, sin descargar hasta que el usuario apruebe una muestra | Pendiente | Sus sonidos son sintetizados: oírlos antes |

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

- **Qué se hizo:** efectos.py sobre 9 cues y sync_audit en la mezcla.
- **Salió bien:** Pista de efectos sola: 8 de 9 en ventana, desfase mediano 0 ms.
- **Salió mal / incidencia:** La categoria transition trae sonidos de scroll y uno sono como clic. efectos.py no coloca ni mezcla.
- **Regla candidata:** Excluir sonidos de scroll de transition y volver a transcribir la mezcla final contra el guion.
- **Herramientas:** no indicadas

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
| Excluir sonidos de scroll de transition y volver a transcribir la mezcla final contra el guion. | banco-pruebas-audio-reel | candidata |
