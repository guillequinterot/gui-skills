# HANDSHAKE — video-editing-ai-agent

> Estado vivo. Se lee en el Paso 0 antes de actuar y se actualiza cuando algo cambia.
> Si este archivo contradice lo que "sabes" de una herramienta, manda este archivo.
> No confundir con `scripts/handshake.py`, que comprueba las **capacidades reales de la máquina en que se
> corre** y escribe `<proyecto>/handshake.json`: este archivo recoge lo que se **verificó una vez, en el PC del
> mantenedor**; el script dice qué hay en el tuyo.

| Campo | Valor |
|---|---|
| Versión | 1.7.0 (`scripts/handshake.py` → `skill_version`) |
| Última actualización | 2026-12-26 por guille (**v1.7: sub-skills de audio** `video-voz`, `video-musica`, `video-efectos`, llamadas solas; voz en latino; `contenido-sin-slop` obligatorio antes de entregar). El mismo día: (**EffectCraft, motor prioritario para motion graphics**; FilmCraft probado en piezas cortas; `references/gramatica-cortes.md`). El mismo día: (**12 principios de animación aprobados**: `references/principios-animacion.md`, V016; EffectCraft probado en 12 pruebas cortas). El mismo día: (**estilo de motion preferido del usuario**: `references/estilo-motion-preferido.md`, V015; se lee por defecto al crear un video). Antes: v1.6, 2026-11-14 (dirección y revisión por lentes, verify_entrega.py, music_edit.py) |
| Skill principal / padre | ninguna (es la skill principal de video) |
| Llama a | `rea-reverse-engineer` (por porción, para entender una web/app de referencia); `video-aprender` (sub-skill: aprender de un link/archivo); `video-voz`, `video-musica`, `video-efectos` (audio); `contenido-sin-slop` (antes de entregar) |
| La llaman | `video-aprender` (usa sus scripts); `direct-visual-design` y `seo-content-system` cuando el entregable es video |

## Herramientas y su estado verificado

Todo lo de esta tabla se verificó **solo en el Windows 11 del mantenedor** (Ryzen 7 3700U, 13.9 GB RAM; Whisper
corre en CPU). Para tu máquina: `python scripts/handshake.py --project <carpeta>` y
`python scripts/selftest.py`.

| Herramienta / MCP | Estado | Verificado el | Notas |
|---|---|---|---|
| Shotcut 26.8.1 + MLT 7.41.0 | verificado | 2026-09-21 | `winget install --id Meltytech.Shotcut`; el ffmpeg incluido **no** trae `drawtext`/`ass`/`subtitles` |
| `scripts/remoto.py` (render y audio en otro PC por SSH) | **activo** | 2026-12-26 | Verificado contra un segundo PC Windows con un trabajo corto por motor: voz (Qwen custom y design, Chatterbox, Kokoro con `--align`), ACE-Step (Vulkan), música de Claude, ffmpeg, `mezclar`, HyperFrames, Shotcut (`melt`) y EffectCraft (`effectcraft-cli render`). El resultado llega solo, con tamaño y sha256 comprobados, y ningún proceso abre ventana. **Sin probar:** piezas largas, PC que se suspende o reinicia a mitad, proyectos con fuentes propias o con proxies de Shotcut reales |
| `shotcut-mcp` 1.5.6 (MIT) | verificado | 2026-09-21 | Registrado a mano (`claude mcp add-json --scope user shotcut …`); `/plugin install` no dejó el plugin. `shotcut_doctor` → `tested` |
| ffmpeg n8.1.2 (el de Shotcut) | verificado | 2026-10-15 | Tres bloqueos conocidos: `alimiter` tras `amix`, `sidechaincompress` con duraciones distintas, dos grafos `asplit+amix` (ver `logs/UPDATE-LOG.md`) |
| HyperFrames 0.8.162 (Apache-2.0) | verificado en Windows | 2026-10-16 | `npx --yes hyperframes@0.8.162`; requiere Node ≥ 22, headless shell de Playwright, FFmpeg por variable de entorno, telemetría desactivada (`references/engine-hyperframes.md`) |
| `faster-whisper` 1.2.1 (`small`, CPU) | verificado | 2026-10-16 | ≈ 1× el tiempo del audio; `hotwords` soportado; incluye Silero VAD |
| Silero VAD (dentro de faster-whisper) | verificado | 2026-10-15 | `scripts/vad_segments.py`; valida cruzado la transcripción |
| `yt-dlp` 2026.08.19 | parcial | 2026-10-16 | YouTube e Instagram **público** OK sin cookies; **cookies, TikTok, videos > 1 h: sin probar**. Requiere autorización personal de cada usuario (ver HANDOFF §2) |
| PyMuPDF 1.27 | verificado | 2026-10-15 | Solo para `--slides` (PDF de diapositivas) |
| `selftest.py` | verificado | 2026-11-14 | v1.6: **45/45** en el PC del mantenedor (291 s); en v1.5.1 fueron 43/43 y 44/44 con `--voz` (Kokoro real); la copia del repo y las junctions de `~/.claude/skills` y `~/.codex/skills` apuntan a la misma carpeta |
| `storyboard_lint.py`, `frame_compare.py`, `sync_audit.py`, `align_script.py`, `glitch_scan.py` | verificado **solo con material sintético** | 2026-11-08 | Plan malo/sano, clon 0.2 s tarde, golpes de ruido con un cue a +30 ms, guion con cifra y mal oído. **Sin probar con material real**, con música densa ni con video natural; umbrales de las fuentes sin calibrar |
| **Kokoro** (`kokoro-onnx` 0.6.1, MIT; modelo `kokoro-v1.0.onnx` + `voices-v1.0.bin`) | **instalado y verificado** | 2026-11-09 | Entorno `~/.gui-skills/kokoro` (fuera del repo, 336 MB de modelos). `scripts/voz_local.py`: ~1× el tiempo del audio en CPU; `matchRate` de Whisper 0.94–0.96 sobre la propia voz. **No se oyó**; licencia del modelo (Apache-2.0 según su tarjeta) **no confirmada aquí** |
| `verify_entrega.py`, `music_edit.py` | verificado **solo con material sintético** | 2026-11-14 | `verify_entrega`: fondo `#0a0a0a` BT.709/TV bien etiquetado pasa; fondo equivocado, duración equivocada y bucle con salto fallan; sin etiquetas avisa y decodifica asumiendo BT.709/TV. `music_edit`: mapa ve los compases 5–8 +13 dB; corte 2×4 compases = 16.000 s. **Sin probar** con un MP4 real de Shotcut/HyperFrames, con música real ni con la costura **oída** |
| Lentes de `assets/critics/` y el refutador | **sin probar** | 2026-11-14 | Son plantillas de proceso (de cinetic, MIT, reescritas); ninguna se ha corrido con una pieza real |
| cinetic, product-film, html-demo, buildfast-skills, taste-skill | **leídas, no instaladas** | 2026-11-14 | Informe con lo no leído (≈ 28 referencias de cinetic): `references/analisis-fuentes/15-*.md`; `design-taste-frontend` sigue instalada como secundaria de `direct-visual-design` |
| `voz_local.py` | verificado (voz real + selftest `--voz`) | 2026-11-09 | Solo se probó con frases cortas en español (`em_alex`, `ef_dora`); sin comparar con ElevenLabs |
| HyperFrames `render --format mov` (ProRes 4444 con alfa) | **verificado** | 2026-11-09 | `yuva444p12le`, alfa 0 en la esquina; 240 fps + `tmix` funciona, pero como motion blur **deja copias fantasma del texto** (pieza real, 2026-12-26): usar desenfoque direccional solo en lo rápido |
| earshot, reanimate, argo, huashu-motion y demás herramientas de las fuentes | **no instaladas** | 2026-11-09 | earshot: lo útil ya está reimplementado sin modelos; reanimate y argo no corren en Windows tal cual |
| EffectCraft 0.27.0 (alfa), CLI sin ventana | **parcial** | 2026-12-26 | 12 principios probados y revisados por fotogramas (1080×1080, 24 fps); curvas iguales a `cubic-bezier`. Sin probar en una pieza real, con audio ni con 3D. Trampas en `references/principios-animacion.md` §3 |
| FilmCraft 0.21.1 (alfa), CLI sin ventana | **parcial** | 2026-12-26 | 16 piezas cortas revisadas por fotogramas y medidas de audio. No transcribe, no abre `.mlt` y exporta 2–3 veces más lento que ffmpeg. Sin probar en una pieza real, a oído ni en la ventana (`references/engines-future.md`) |
| `voz.py`, `musica.py`, `musica_claude.py`, `efectos.py` (v1.7) | **parcial** | 2026-12-26 | Probados sin generar audio: `voz.py --doctor/--dry-run`, `musica.py ace --dry-run`, `revisar` sobre una pieza real, `efectos.py elegir`, 6 pruebas de audio del selftest. **Sin probar:** generar voz o música, `--corregir`, el trabajador de Chatterbox. El selftest completo **no** se corrió en v1.7 (crea audio) |
| CapCut / Canva / Premiere Pro / After Effects | sin probar | — | Stubs `not_configured` (`references/engines-future.md`); no prometer capacidades |
| macOS / Linux | sin probar | — | Nada de la skill se ha ejecutado fuera de Windows; las rutas de `handshake.py` y el instalador `.ps1` son de Windows |

## Capacidades confirmadas

- Comprensión de video completo (mapa de planos, movimiento, voz, silencios, fotogramas clave con presupuesto, hojas de contacto) con 3 videos reales y un video largo de 10 min (144 planos).
- Edición por EDL → proyecto de Shotcut (`edl_to_shotcut.py`), color por clip (`grade.py`), subtítulos palabra por palabra en Shotcut, mezcla de música y normalización de loudness (objetivo ≈ −16 LUFS).
- Piezas desde cero con HyperFrames: render 1080×1920 y 1080×1170, `--batch` con variables, `snapshot`, push entre páginas con `cut_dip.py` (hueco 0 %), música al compás con `beat_grid.py` (122 BPM medidos, fase +0 ms).
- Biblioteca de videos aprobados (`save_approved.py`: `add` exige cita textual; `suggest`/`recipe` al empezar) — 1 entrada (V001, anonimizada).
- **v1.6 (sintético):** verificar un entregable decodificando (`verify_entrega.py`: duración al fotograma, etiquetas BT.709/TV, fondo real, costura de bucle, pico tras el códec) y mapear/cortar la música por compases (`music_edit.py`). **Proceso nuevo sin probar:** dirección con plan de tiempo y tratamiento, revisión por lentes con refutador (`references/direccion-y-revision.md`).
- **v1.5 (sintético):** validar un plan en tabla o `timeline.json` (`storyboard_lint.py`), medir el offset de cada golpe de sonido contra su cue y el volumen del MP4 (`sync_audit.py`), comparar un clon con su referencia (curva de actividad, ventana de movimiento, desfase óptimo) y medir la costura de un bucle (`frame_compare.py`), y unir un guion con los tiempos por palabra de Whisper con `matchRate` (`align_script.py`).
- `video-aprender` (modos `contenido`, `reunion`, `estilo`): clase pública del MIT OCW (8 min, ecuaciones verificadas con Python), 11 reels públicos de Instagram en lote (26.2 min), clase sintética y pizarra sintética (6/6 estados).

## Pendientes abiertos

- [ ] **v1.7:** correr `selftest.py --voz` completo; primera pieza real con voz, música y efectos de las sub-skills; escuchar.
- [ ] **v1.7:** enlazar las tres sub-skills en `~/.claude/skills` (`tools/install.ps1`) tras publicar.
- [ ] **v1.7:** decidir la muestra de 10 efectos de `wyzowl/sfx-kit`.
- [ ] **v1.6, probar con una pieza real** el plan de tiempo con porcentajes, el tratamiento (prueba del competidor, acción central), las lentes y el **refutador**; anotar en el HANDOFF cuál lente sirvió y cuál sobró, y calibrar el «estándar con números» (`direccion-y-revision.md` §3, umbrales de cinetic sin calibrar).
- [ ] **v1.6, decisiones de Guille:** objetivo de volumen por destino (**−14** que usa cinetic para feed frente a **~−16** nuestro); si el «estándar con números» pasa a ser regla tras una pieza; **oír** un empalme de `music_edit.py cut` y confirmar que no corta una nota.
- [ ] **v1.6:** leer las ~28 referencias de cinetic que no se leyeron (`sound.md`, `copy-and-type.md`, `transitions.md`, `camera.md`, `imagery.md`…) si una pieza real lo pide; probar si una demo HTML «función pura de `t`» (`narracion-y-demos.md` §7) se renderiza a MP4 con HyperFrames; evaluar si `create-svg-skill` de buildfast sirve a `design-logo-vector` (no se evaluó).

- [ ] **v1.5, probar con una pieza real** `storyboard_lint.py`, `sync_audit.py`, `frame_compare.py` y `align_script.py` y **calibrar los umbrales** con material de Guille; añadir lo aprendido al HANDOFF.
- [ ] **v1.5.1, decisiones de Guille:** resolver los conflictos de `references/motion-recetas-y-camara.md` §9 (movimiento ocioso, deriva de cámara) con una pieza; (resuelto el 2026-12-26: las muestras se oyeron y hay orden de voces, sin Santa); confirmar la licencia del modelo Kokoro.
- [ ] **v1.5:** el **hilo de Reddit** no se pudo leer (bloqueado): si Guille pega el texto, revisarlo y añadir sus hallazgos; leer `mexicat/pdoom-video` y `JohnHeibel/ClaudeAnimationBase` (MIT).
- [ ] **v1.5.1:** probar los criterios de `glitch_scan.py` con material real. (El motion blur por 240 fps + `tmix` se probó el 2026-12-26: copias fantasma del texto, descartado.)
- [ ] **EffectCraft, primera pieza real:** el usuario ya lo eligió como prioritario para motion graphics; falta hacer 10–12 s de una pieza real y compararlos con HyperFrames. No se retira ningún motor.
- [ ] **FilmCraft con videos reales** (decisión abierta del usuario): montar uno completo con voz y música, escucharlo y retocar el proyecto en la ventana.
- [ ] **Gramática de cortes:** aplicarla en una pieza real, ajustar las cifras de partida y comparar a oído `tri` con `qsin` en las uniones de voz.
- [ ] **Principios de animación (V016):** aplicarlos en una pieza de marca y anotar qué cifras se ajustan; confirmar con Guille el reparto por género del rebote.
- [ ] **Estilo preferido (V015):** probarlo con una segunda pieza de otra marca y anotar qué se hereda bien; confirmar en un teléfono las zonas seguras y la compresión; saber su opinión sobre efectos y música.

- [ ] Carve (`carve_music.py`) frente a EQ estático y regla «No sidechain» — necesita una pieza con voz en off y escuchar 3 versiones.
- [ ] Subtítulos con `hf_captions.py` **renderizados** en HyperFrames (la agrupación está probada; el render no).
- [ ] Preferencia estética con/sin empuje de cámara en fotos — el usuario aprobó la pieza sin elegir (V001).
- [ ] Bloques instalables del catálogo de HyperFrames (solo se probó la búsqueda `catalog --query`).
- [ ] Sincronía de la rejilla de compás **confirmada a oído** (solo medida).
- [ ] Cookies de yt-dlp, TikTok y videos de más de 1 h.
- [ ] `video-aprender`: una reunión real con varias personas (sin diarización), grabaciones de pantalla reales (solo sintéticas), cuándo conviene el modelo `medium` en vez de `small` + glosario, OCR de cifras de gráficos, procesar 2 reels en paralelo.
- [ ] Activar CapCut/Canva/Premiere/After Effects solo con su checklist de `references/engines-future.md`.
- [ ] Verificar la skill en macOS/Linux y con otro usuario (nadie más la ha instalado aún).

## Límites conocidos

- Claude **no oye ni ve video**: lee texto (transcripción) e imágenes (fotogramas). No se oye música ni efectos; el movimiento es una medida, no semántica; Whisper alucina sobre música (el script lo marca `SOSPECHOSO`).
- «Gradual/animado» es una heurística; con stop-motion genera falsos cortes.
- Sin diarización: no se sabe quién habla.
- Un `.py` con una ruta de Windows pegada puede corromperse (`\v` → tabulador vertical): se detectó y corrigió en esta migración (`fetch_reference.py`, `video_understand.py`, `install-shotcut-stack.ps1`).
- Rutas y comandos de `install/` y de `engine-hyperframes.md` están escritos para Windows.

## 2026-12-27 Bogotá - Claude Pro CLI - render remoto y alerta de voz

- **HyperFrames remoto:** `HYPERFRAMES_RENDER_DETACHED=1` ya va en `remoto_equipo.py`. Verificado con un render real de 51 s (con la misma línea en una copia de los scripts) y con prueba de que el motor recibe la variable.
- **Voz con aviso de Whisper:** estado `alerta` (código 4) en vez de `fallo`; la entrega llega con `ALERTA-VOZ.txt`. Verificado en el equipo remoto real con una voz Kokoro corta (25 s) y con prueba de regresión.
- **Pruebas:** las de `remoto` y `voz` del selftest, 17/17, y `test_qa_remoto.py`, 3/3. El `selftest.py` completo no se corrió (renderiza en la laptop).
- **Equipo remoto ya usado en una pieza real** (voz Qwen, ACE-Step, música de Claude, HyperFrames y mezcla) de 51 s, aprobada por el usuario (V017). Sigue sin probar un equipo que se suspende o reinicia a mitad.

## 2026-12-26 22:30 Bogota - Codex - QA remoto parcial

No publicar aun: los argumentos libres de los motores no estan aislados y pueden escribir fuera del trabajo; falta cerrar y probar ese limite. La entrega rechaza salidas vacias y enlaces, y el cotejo de voz detecta omisiones y palabras adicionales. Ver el registro de trabajos.

## 2026-12-26 22:47 Bogota - Claude Team CLI - guardas del equipo remoto

Cerrados los cuatro riesgos del QA de Codex, como guarda contra descuidos (no es una frontera de seguridad): los argumentos de `lanzar render` no salen de la carpeta del trabajo, un .cmd no recibe caracteres que cmd.exe ejecute, los enlaces no se siguen y la espera termina sola y no se duplica. selftest 68/70 (yt-dlp y fitz, ya fallaban). Rama sin publicar; lo decide el usuario.
