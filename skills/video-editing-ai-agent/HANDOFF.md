# HANDOFF — video-editing-ai-agent

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`.
> Historial técnico detallado (cada cambio de la skill, con su evidencia) → `logs/UPDATE-LOG.md`
> (tabla) y `logs/update-log.jsonl` (máquina). Protocolo de handshake/handoff **de un proyecto de video**
> (`video-handoff.md`, `handshake.json`) → `references/handoff-handshake.md`: no confundir con este archivo,
> que es el de la **skill**.

## 1. Qué es y cuándo se usa

Skill **única** de edición de video con IA: entiende un video completo (mapa de planos, movimiento, voz y
fotogramas clave), edita y corta por transcripción, anima (HyperFrames, HTML → MP4), subtitula, corrige color,
mezcla y normaliza audio, produce piezas desde cero (encargo → guion → storyboard → render → verificación) y
exporta. Motores activos: **Shotcut/MLT** (vía `shotcut-mcp`, proyectos `.mlt` editables), **ffmpeg** y
**HyperFrames**. CapCut, Canva, Premiere Pro y After Effects están planificados, **no activos**
(`references/engines-future.md`).

Relación con otras skills:
- **`video-aprender`** (sub-skill, misma familia): aporta el *proceso* de aprender de un link/archivo (clase,
  reunión, referencia) y ejecutar tras confirmación; **sus scripts viven aquí**, en `scripts/`
  (`video_aprender.py`, `slides_extract.py`, `save_learning.py`, `aprender_lote.py`, `fetch_reference.py`…).
- **`rea-reverse-engineer`** (apoyo): se le llama por porción para entender una **web/app** de referencia
  (movimiento, easing, secuencia). El video como tal lo entiende esta skill (`video_understand.py`).
- No hay otra skill de video instalada en `~/.claude/skills`: esta es la única fuente de verdad para video
  (plugins/skills de terceros de HyperFrames, Brag o scrapers **no** se instalan).

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh` la enlazan en `~/.claude/skills/`);
  no se copia a mano. Los scripts se llaman por ruta relativa a la skill o por
  `~/.claude/skills/video-editing-ai-agent/scripts/...` (resuelve al mismo clon).
- **Memoria de la skill** (`memoria/videos-aprobados.*`, `memoria/aprendizajes.*`): viven **dentro de la skill**
  (ruta relativa a los scripts) y se versionan con el repo, ya anonimizadas. `$VEA_MEMORY_DIR` apunta a otra
  carpeta si alguien prefiere una memoria privada fuera del repo.
- Guía completa del stack: `install/INSTALAR-EN-OTRO-CLAUDE-CODE.md` y `install/install-shotcut-stack.ps1`
  (`-DryRun`, `-SkillOnly`, `-WithHyperFrames`). **Verificado solo en el Windows 11 del mantenedor.**
- Dependencias externas (versión con la que se verificó):

| Dependencia | Para qué | Verificado con |
|---|---|---|
| Python ≥ 3.10 + `faster-whisper`, `pillow`, `numpy` | transcripción local por palabra (+ VAD Silero incluido), PNG de texto, mediciones | Python 3.12; faster-whisper 1.2.1 (modelo `small`, CPU); numpy 2.4; Pillow 12.2 |
| Shotcut (+ `melt`, `ffmpeg`, `ffprobe` incluidos) | editor y render de proyectos `.mlt` | Shotcut 26.8.1, MLT 7.41.0, ffmpeg n8.1.2 (sin `drawtext`/`ass`/`subtitles`) |
| `shotcut-mcp` (MIT, `matrodrigs/shotcut-mcp`) | MCP que controla `.mlt` | v1.5.6, commit `f1b78d350a99…` |
| Node ≥ 22 + `npx hyperframes@0.8.162` + `chrome-headless-shell` de Playwright | motor HyperFrames (HTML → MP4) | Node 22.15.0; hyperframes 0.8.162; headless shell 148 |
| `yt-dlp` (Unlicense) | material de referencia (`fetch_reference.py`) | 2026.08.19 (YouTube e Instagram público OK) |
| PyMuPDF (opcional) | leer PDF de diapositivas (`--slides`) | 1.27 |

- **Pasos de entorno que dependen de la máquina** (ver `references/engine-hyperframes.md` y
  `scripts/handshake.py`, que imprime un `env_block_git_bash` listo para pegar): en Windows, 3 arreglos
  obligatorios para HyperFrames (navegador headless de Playwright en `HYPERFRAMES_BROWSER_PATH`, FFmpeg/FFprobe de
  Shotcut por `HYPERFRAMES_FFMPEG_PATH`/`HYPERFRAMES_FFPROBE_PATH` sin tocar el `PATH`, telemetría desactivada).
  En macOS/Linux **no hay nada verificado**: comprobar con `scripts/handshake.py` y `scripts/selftest.py`.
- **Autorización de yt-dlp y cookies (personal):** requiere autorización explícita de **cada usuario**; el
  mantenedor la tiene concedida en su PC desde 2026-10-15. Las protecciones de `fetch_reference.py` (un video por
  llamada, sin cookies por defecto, salida solo en la carpeta del proyecto, `fetch-log.jsonl`) valen siempre.
- Tras instalar o cambiar `scripts/`: `python scripts/selftest.py` (≈30 s; `--speech`, `--whisper`, `--network`,
  `--hyperframes` para pruebas ampliadas). Último resultado conocido: 35/35.

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-09-21 | Skill **única** de video; Shotcut (MLT vía shotcut-mcp) + ffmpeg como motores activos; CapCut/Canva/Premiere/After Effects como stubs `not_configured` | Guille | Un solo flujo, handshake con capacidades reales; no prometer motores sin probar |
| 2026-09-21 | Texto en pantalla = PNG (Pillow) + `overlay`, o clips de texto de Shotcut | Guille (por evidencia) | El ffmpeg de Shotcut no trae `drawtext`/`ass`/`subtitles` |
| 2026-09-21 | Mezcla de música bajo voz: regla **«No sidechain»** de banda completa (ganancia fija bajo voz) por defecto | Guille | Un sidechain de banda completa bombea (medido en una edición real); `carve_music.py` queda como alternativa **a comparar a oído** |
| 2026-09-21 | Volumen con fundidos: interpolación `linear`, nunca `smooth` | Guille (por evidencia) | `smooth` se pasa hasta +3 dB en el tramo plano |
| 2026-09-21 | Nada se exporta ni se sube sin petición explícita en ese turno; exportar = archivo nuevo, nunca sobrescribir | Guille | Reversibilidad |
| 2026-10-15 | **HyperFrames adoptado** como motor de animación compuesta (probado en Windows) | Guille | HTML → MP4 sin editor intermedio, Apache-2.0, encaja con el flujo HTML-first |
| 2026-10-15 | **Remotion rechazado** | Guille | Licencia que cambia con el tamaño del equipo (de pago a partir de 4 personas); HyperFrames cubre lo mismo |
| 2026-10-15 | **Silero VAD adoptado** (ya viene dentro de `faster-whisper`) y usado para validar transcripciones | Guille | Sin instalar nada; detecta alucinaciones de Whisper sobre música |
| 2026-10-15 | **yt-dlp** adoptado con protecciones en código; scrapers/descargadores de terceros rechazados | Guille | Eludir login o límites no es aceptable; ver `references/analisis-fuentes/13-…` |
| 2026-10-15 | Push entre páginas a sangre completa (0.6 s, `power3.inOut`, sin opacidad) en vez de *cut-the-curve* | Guille (por evidencia) | *cut-the-curve* deja un fotograma atenuado con franja oscura en páginas ilustradas; `cut_dip.py` mide hueco 0 % con el push |
| 2026-10-15 | El **banco de pruebas de video** (animaciones y videos de prueba) se da por cerrado | Guille | Ya cumplió su función (validar comprensión, VAD, HyperFrames); no se retoma |
| 2026-10-16 | Sub-skill **`video-aprender`**: aprende y propone, **no ejecuta sin confirmación**; todo en local | Guille | Reuniones confidenciales; evidencia o no se afirma |
| 2026-10-16 | **Biblioteca de videos aprobados**: cada pieza que el usuario aprueba se guarda con su **cita textual**, lo bueno, lo malo y lo «sin decidir» (`scripts/save_approved.py`) | Guille | Un video aprobado es la evidencia más fuerte de gusto, pero la receta es **recomendación con origen, no orden**; lo sin decidir no es preferencia |
| 2026-10-16 | Empuje de cámara en piezas al compás: sutil (≤ 8 %) y señales ancladas al compás en cada pausa ≥ 1 s (**provisional**); la preferencia estética con/sin empuje **sigue sin decidir** | Guille (parcial) | Medido: sin empuje el gancho queda congelado; no se midió qué «se ve mejor» |
| 2026-10-16 | Migración al repo gui-skills: memoria dentro de la skill, sin rutas personales, autorizaciones de herramientas personales por usuario | Guille | Compartir las skills con otras personas sin exponer clientes ni credenciales |
| 2026-11-08 | **v1.5:** se integran como **candidato** las ideas de 13 fuentes de motion graphics (plan validado antes de renderizar, sincronía de sonido medida, comparación con una referencia, guion alineado con la voz, cámara y ritmo con números). **Ninguna herramienta externa se instala** y no se copia código de terceros | Guille pidió integrar lo aprendido; la regla de no instalar queda **pendiente de su OK** | Entender, no copiar; varias fuentes no funcionan en Windows (reanimate, argo, huashu-motion) o tienen riesgos (cadena de suministro en `argo add`, GSAP con licencia propia, afiliados en take-one) |
| 2026-11-08 | Todo valor numérico tomado de esas fuentes (umbrales, offsets, duraciones) es **punto de partida sin calibrar**: se dice cuál se usó. Los conflictos con `motion-doctrine.md` (movimiento ocioso, deriva de cámara) **se dejan sin resolver** hasta una pieza real (`references/motion-recetas-y-camara.md` §9) | Pendiente de Guille | Las fuentes miden su propio gusto (p. ej. 13 videos de un autor); aquí no se midió nuestro material |
| 2026-11-08 | Voz local (Kokoro, ~400 MB) y earshot (1.1 GB opcionales) quedan como **candidatos que requieren aprobación explícita** | Pendiente de Guille | Peso, calidad de las voces en español sin escuchar, y que hoy la voz de marca va por ElevenLabs |
| 2026-11-09 | **Kokoro instalado** (voz local, entorno fuera del repo) y se resuelven los pendientes de v1.5 que dependían de Guille: leer lemo-opuscar y mg-styles-15, copiar la biblioteca CC0 de efectos, escribir `glitch_scan.py`, probar el alfa de HyperFrames. **earshot no se instala** (lo útil ya está reimplementado sin modelos) | Guille («haz todo lo apruebo e instalar kokoro») | Voz local gratis para borradores y tiempos; la voz de marca sigue en ElevenLabs hasta que Guille escuche una muestra |
| 2026-12-26 | Los **12 principios de animación** pasan a regla (`references/principios-animacion.md`); sus cifras quedan como valores de partida de un solo autor. El conflicto con la regla de rebote queda anotado, con una propuesta por género. **Ningún motor se retira** por EffectCraft hasta una prueba revisada en una pieza real | Guille («los 12 fundamentos quedaron geniales»); el reparto por género es propuesta | Vio las 12 pruebas hechas en EffectCraft; su meta es pasar a la suite Craft |
| 2026-12-26 | **EffectCraft es el motor prioritario para motion graphics**; la edición combina FilmCraft o Shotcut con HyperFrames y ffmpeg, y el motion se monta encima. **FilmCraft queda abierto** hasta probarlo con videos reales. Ningún motor se retira | Guille («a nivel de motion graphics brutal 10 de 10 queda como prioritario en ese tipo de videos») | Lo decidió tras ver las pruebas cortas; ninguno de los dos se ha usado aún en una pieza real |
| 2026-12-26 | Audio en tres sub-skills (`video-voz`, `video-musica`, `video-efectos`) que la skill llama sola; orden de voces y de música del usuario; se levanta «no sintetizar música» (los efectos siguen sin sintetizarse) | Usuario | Las pidió tras oír muestras de voz y música |

## 4. Registro de trabajos

> Una entrada por trabajo terminado o implementado y aprobado. Solo se agregan entradas al final; las
> correcciones van como entrada nueva. Casos solo con código `caso-<tipo>-<NN>`. Formato:
> `templates/entrada-de-trabajo.md`. Se escribe con `tools/log_job.py`.

<!-- registro:inicio -->

### 2026-09-21 · caso-video-02 · guille

- **Qué se hizo:** Primera edición real de la skill: serie de Reels verticales para un cliente, con Shotcut (proyectos `.mlt` vía shotcut-mcp) y ffmpeg. Reels de b-roll sin voz (hook palabra por palabra, escenas con frase completa, `dissolve` de 10 f, CTA de 4 s; 3 en un solo pase por script), Reels con voz a cámara en lote (recorte por envolvente de energía, copy oficial alineado con los tokens de Whisper, RNNoise), un antes/después de 15.2 s y normalización de loudness (Reel 13: −19.3 → −16.0 LUFS sin tocar la imagen). Se creó la v1.0.0 de la skill y se integró el oficio de `browser-use/video-use` (v1.1.0).
- **Salió bien:** Proyectos revisados con contact sheet antes de exportar; reels exportados de 15.2–17.4 s con picos ≤ −2.7 dBFS; elección del tramo de música por energía por segundo (el subidón cae en la Escena 2, ~7.5 s) con ganancia `min(−15.5 − LUFS_tramo, −2 − pico_tramo)`; copy oficial alineado con difflib; medir la música bajo la voz restando el export con música menos el export sin música.
- **Salió mal / incidencia:** `add_transition` solapa clips y acorta el total (539 → 505 f); `smooth` en fundidos de volumen se pasó +3 dB; `remove_item` sin ripple deja hueco en la pista de audio; `xfade=zoomin` sale pixelado (usar `smoothleft/smoothup` o `luma`); el CSV público de la hoja de copy iba por detrás de la versión del cliente (mandaron las capturas); el catálogo de stock de Magnific/Freepik no tiene audio; el conector de Drive no veía las carpetas del usuario (subida manual).
- **Regla candidata:** Aprobar UNA sección antes de replicar el patrón en todo el lote; los `item_ref` de shotcut-mcp son por revisión (reinspeccionar tras cada edición, alias `@x` en lote).
- **Herramientas:** Shotcut 26.8.1; MLT 7.41.0; shotcut-mcp 1.5.6; ffmpeg n8.1.2; Python 3.12; faster-whisper `small`.

### 2026-10-15 · banco-pruebas-video · guille

- **Qué se hizo:** Comprensión de video completo (v1.2): `video_understand.py` (planos, movimiento, voz, silencios, fotogramas clave con presupuesto, hojas de contacto) y `frame_probe.py` (ráfaga, recorte ampliado, mapa de cambio) probados con dos videos reales del banco de pruebas (una animación de 40 s con voz y un stop-motion de 9.7 s con música). Después, VAD (Silero vía faster-whisper) con validación cruzada de la transcripción (v1.3) probado en 3 videos.
- **Salió bien:** Las hojas de contacto se leyeron y contrastaron con el mapa; 6 silencios detectados coincidieron con los límites de frase de Whisper; el VAD (0.51 s para 40 s) detectó que un video tenía 5.04 s de audio en 15.12 s de video.
- **Salió mal / incidencia:** Silencios medidos contra el suelo de ruido marcaban pausas entre palabras de una narración comprimida (ahora p90 − 20 dB con ventana de 0.25 s); Whisper alucinó «Subtítulos por la comunidad de Amara.org» sobre música (filtro `no_speech`/`logprob`/frases típicas + VAD); la heurística «seco vs gradual» genera falsos cortes en stop-motion cuando un objeto grande entra en cuadro (sigue como candidato).
- **Regla candidata:** «Gradual/animado» es heurística, no medida: validarla con más material (fundidos reales, whip-pan, speed ramps) antes de promoverla.
- **Herramientas:** ffmpeg n8.1.2; numpy 2.4.4; Pillow 12.2; faster-whisper 1.2.1 (`small`, CPU).

### 2026-10-15 · banco-pruebas-video · guille

- **Qué se hizo:** Primera prueba de HyperFrames en Windows con una animación de ilustraciones (1080×1170, 30 fps, 40.5 s, con voz): `check`, `snapshot`, `render` (19.5 MB, 2 min 17 s) y comparación de dos versiones de transición entre páginas (*cut-the-curve* v1 frente a push v2) medidas con el nuevo `cut_dip.py`. En la misma sesión se instaló yt-dlp (probado con un video público de YouTube: `info`, video de 15 s, subtítulos) y se escribió `fetch_reference.py` con protecciones.
- **Salió bien:** El push de 0.6 s `power3.inOut` sin opacidad dio hueco 0 % (gap máx. 19.8 % y 16.7 % del ancho con *cut-the-curve* → 0 %); duración del render 40.57 s frente a 40.54 s esperados; selftest 20/20 con prueba de mutación (rompe 2 correcciones y falla 3 pruebas).
- **Salió mal / incidencia:** En Windows, `chrome.exe --version` abre el navegador completo y agota el chequeo de HyperFrames → usar el `chrome-headless-shell` de Playwright; FFmpeg no está en el `PATH` → variables `HYPERFRAMES_FFMPEG_PATH`/`HYPERFRAMES_FFPROBE_PATH`; telemetría activa por defecto → desactivar; `fetch_reference`: `commonpath` falla entre discos, `--max-downloads 1` aborta los metadatos, YouTube responde 429 a subtítulos auto-traducidos; tres bloqueos de ffmpeg n8.1.2 (`alimiter` tras `amix`, `sidechaincompress` con duraciones distintas, dos grafos con `asplit+amix`) resueltos con pasadas separadas, `apad` y tiempo límite en toda llamada.
- **Regla candidata:** *cut-the-curve* es para elementos sueltos sobre un fondo común; para páginas a sangre completa usar push con contacto (pendiente de repetir en otra pieza para promoverla).
- **Herramientas:** hyperframes 0.8.162; Node 22.15.0; ffmpeg n8.1.2; chrome-headless-shell 148 (Playwright); yt-dlp 2026.08.19.

### 2026-10-16 · caso-reel-01 · guille

- **Qué se hizo:** QA final de la skill con un video desde cero: Reel vertical de 29.9 s (1080×1920) para un cliente de rotulación, ruta `musica-al-compas` (8 fotos + 1 video mudo + música de 122 BPM, sin voz), con brief y storyboard con textos, 7 escenas, push entre páginas, fotos en tarjeta con fondo desenfocado de marca y cierre con CTA. Aprobado por el usuario; guardado como V001 en `memoria/videos-aprobados.md`. Se escribió `references/errores-conocidos-y-aciertos.md` y se subió la skill a v1.4.0 (`beat_grid.py`, `motion_energy.py`, `save_approved.py`).
- **Salió bien:** `--batch` con variables (dos variantes comparables con una orden, 2 m 20 s – 2 m 40 s cada una); verificación en orden check → snapshot → render → ebur128 → cut_dip → self_eval → motion_energy (−15.3 LUFS, pico −1.3 dBFS, hueco 0 % en los 4 push); señales ancladas al compás en cada pausa ≥ 1 s (fotogramas casi inmóviles 189 → 71 de 896); fotos en tarjeta + fondo desenfocado: ninguna foto pixelada; el cierre salió de una captura del Instagram de la marca en un solo mensaje.
- **Salió mal / incidencia:** Los datos de contacto del CTA se pidieron al final → rehacer la escena (+5 min); rejilla de compás por autocorrelación gruesa (123 BPM) desplazó los cortes hasta 0.2 s → render completo repetido (~6 min; arreglado con `beat_grid.py`: 122.0 BPM, fase +0 ms); dos `tl.set` sobre el mismo elemento dejaron una escena fuera de cuadro y `check` salió en verde (solo lo vio `snapshot`); un `index_v1.html` dentro del proyecto dio `multiple_root_compositions`; texto con contorno transparente dio `text_not_painted`; un `<video>` con `data-start` no puede ir dentro de una escena con `data-start`; `hyperframes beats` necesita `HYPERFRAMES_FFPROBE_PATH`; un archivo de 36 MB no cabía en el envío (copia ligera con `-crf 24` marcada como vista previa).
- **Regla candidata:** Pedir de una vez CTA, contacto e idioma en el brief y medir la música (`beat_grid.py`) antes del primer render; aprobar la pieza no es elegir entre variantes (lo «sin decidir» se registra aparte).
- **Herramientas:** hyperframes 0.8.162; ffmpeg n8.1.2; numpy; Python (selftest 27/27 al cierre, 31/31 tras `save_approved`).

### 2026-10-16 · caso-aprendizaje-reels-01 · guille

- **Qué se hizo:** 2.º uso real de `video-aprender`: 11 reels públicos de Instagram sobre ML y cuantitativo para trading (25 min de audio) procesados en un lote reanudable (`aprender_lote.py`), sin cookies, en 26.2 min; 6 gráficos/fórmulas leídos de fotogramas y recalculados con Python (GARCH, triple barrera, Sharpe deflactado, probabilidad de stop por régimen). Las ideas se registraron como hipótesis de solo investigación en los proyectos de trading del usuario (`caso-trading-01`), como propuesta y sin tocar su handshake controlado. Resultado: v1.4 de la sub-skill (glosarios de dominio `assets/glosarios/trading.json`, muestreo de fotogramas automático, `--rapido`).
- **Salió bien:** Instagram público sin cookies 11/11; `--rapido` ahorra 18 % (47.4 s → 38.9 s) con 98.8 % de palabras iguales; el glosario como `hotwords` dejó «GARCH» bien las 9 veces; el muestreo de fotogramas (hoja de contacto + más nítido de ±0.5 s + fotogramas donde la voz señala la pantalla) mostró los 6 gráficos de un reel con 16 fotogramas; una afirmación del reel se refutó recalculando (0.99^100 = 37 %).
- **Salió mal / incidencia:** El detector de estados estables dio 0–3 estados en reels con 6 gráficos (cámara filmando un monitor con manos delante) → muestreo de fotogramas; `initial_prompt` de Whisper solo actúa en la 1.ª ventana de 30 s → usar `hotwords`; voz e imagen discreparon en cifras (51 % visto) → manda la imagen; `fetch_reference.py` se negó a escribir dentro de la carpeta de la skill porque el `-o` por defecto es la carpeta actual (siempre `-o <proyecto>`).
- **Regla candidata:** El contenido de captación comercial da **pistas, no evidencia**; varias piezas de una misma cuenta cuentan como **una** fuente; recalcular todo lo recalculable antes de tomar una idea.
- **Herramientas:** yt-dlp 2026.08.19; faster-whisper 1.2.1 (`small`, CPU, `hotwords`); ffmpeg n8.1.2; Pillow; numpy.

### 2026-10-16 · caso-reel-02 · guille

- **Qué se hizo:** Rehacer un Reel de motion graphics vertical de 30 s (1080×1920) para un cliente, tras rechazar el usuario la versión entregada por otra IA (voz de 10.8 s en un video de 30 s, escenas encimadas). Se auditó voz y escenas, se rehizo en HyperFrames con voz aprobada, subtítulos palabra por palabra, objetos neón recortados en local y push al compás. Aprobada por el usuario en su versión 4 (V002 de la biblioteca de videos aprobados); la sección 6 de errores-conocidos-y-aciertos.md recoge la lección.
- **Salió bien:** Línea gráfica aprobada del cliente respetada; check 62/62 sin errores; hueco de push máximo 6.2 %; 54 de 899 fotogramas casi inmóviles; −15.7 LUFS, pico −1.8 dBFS; recortes de objetos neón hechos en local con 0 gasto; guion presentado antes de gastar créditos de voz.
- **Salió mal / incidencia:** Era la segunda versión: la anterior fue rechazada. Dos pushes seguían con hueco de 4–6 % tras el primer ajuste; la muestra de voz rechazada ya se había cobrado; los descendentes se recortaban con padding de 8 px. Incidencia: Escenas que solo se mostraban y nunca se ocultaban dejaron texto encimado en 4 de 6 fotogramas; adelantar entradas dejó tramos quietos nuevos (191 a 244 fotogramas), resueltos con empuje de cámara 1.0 a 1.028 y barrido en las pausas.
- **Regla candidata:** Al rehacer una pieza rechazada, comparar primero la duración de la voz con la del video y revisar una hoja de contacto del estado heredado antes de tocar el diseño.
- **Herramientas:** hyperframes; ffmpeg; transcribe_words.py; cut_dip.py; motion_energy.py; snapshot; stock Magnific (recortes locales)

### 2026-10-16 · caso-reel-02 · guille

- **Qué se hizo:** Variante a pedido del cliente del Reel aprobado (V002): se sustituyó la persona de la escena 5 por una persona del cliente, sin tocar la animación. Recorte local con make_person_cutout.py (flood fill y GrabCut sobre fondo cuadriculado), un único archivo person.png a reemplazar, y render_and_verify.sh. Aprobada por el usuario como cliente-v1 (V003 de la biblioteca).
- **Salió bien:** Cambio de persona sin tocar la animación; métricas idénticas a V002 (54 de 899 fotogramas casi inmóviles, hueco de push máximo 5.2 %, −15.7 LUFS, pico −1.8 dBFS); cero créditos gastados.
- **Salió mal / incidencia:** Dos iteraciones de layout hasta evitar que el titular y las fichas taparan el rostro.
- **Regla candidata:** Dejar cada pieza con un único archivo sustituible para las variantes del cliente (p. ej. person.png) y un script de render y verificación que repita las mismas métricas.
- **Herramientas:** make_person_cutout.py; render_and_verify.sh; hyperframes; ffmpeg; cut_dip.py; motion_energy.py

### 2026-10-17 · caso-reel-03 · guille

- **Qué se hizo:** Video explicativo vertical (61 s) y horizontal (101 s) de comparacion de herramientas, con voz TTS, subtitulos palabra por palabra y push al compas; correccion de hechos de producto empalmando 2 frases de voz por video en lugar de regenerar la voz
- **Salió bien:** Empalme de frases sobre la voz ya aprobada (corte en los silencios, ganancia igualada, re-transcripcion y recalculo de subtitulos/empujes) cuesta ~58 cr frente a ~384 cr de regenerar todo; verificacion con vista previa comprimida para enviar al usuario
- **Salió mal / incidencia:** El guion se escribio con datos de una web desactualizada (producto 'proximamente', una sola plataforma) y el usuario lo corrigio con la voz ya generada; el render horizontal tarda ~12 min y dio REVISAR (6 tramos quietos, hueco 11.5 % en el corte final) aprobado asi Incidencia: Los datos de producto de la web del cliente no eran fiables; preguntar o declarar el supuesto antes de gastar creditos de voz
- **Regla candidata:** Antes de generar voz, confirmar con el usuario el estado de producto y plataformas; la web puede estar desactualizada
- **Herramientas:** hyperframes 0.8.162, faster-whisper, ffmpeg, Magnific TTS

### 2026-11-02 · caso-video-blog-01 · guille

- **Qué se hizo:** Video horizontal de YouTube de 4:20 (31 pantallas, diseno v2: degradados, vidrio, titulares ligeros, objeto 3D) con la voz y los subtitulos ya generados; render, normalizacion de audio y paquete de entrega (titulo, descripcion con capitulos y fuentes, miniatura)
- **Salió bien:** Pantallas cortas ancladas a frases; fondo global sin desenfoque (sin fotogramas negros); aprobado por el usuario a la primera tras ver capturas y el video
- **Salió mal / incidencia:** Render de 21 min 44 s por version; 34 % de fotogramas con movimiento solo suave; el trabajo previo se corto por el limite de gasto mensual de la organizacion Incidencia: composition_heavy_overlay_count_high (121 elementos): se paso el fondo a una capa global y se quito backdrop-filter; ids repetidos de seguidores corregidos
- **Regla candidata:** Con mas de ~40 elementos con degradado o desenfoque en una composicion, usar fondo global y vidrio sin backdrop-filter
- **Herramientas:** hyperframes 0.8.162, ffmpeg, motion_energy.py, self_eval.py, save_approved.py

### 2026-11-03 · caso-video-blog-01 · guille

- **Qué se hizo:** Reel vertical de 49 s (Instagram + Short) rehecho en el diseno v2 de HyperFrames reutilizando la voz del reel v1: 11 pantallas, fondo global sin backdrop-filter, barridos alternos, subtitulos fuera de las zonas de interfaz de Instagram, sin personas con expresion negativa. Aprobado por el usuario (V009).
- **Salió bien:** Reutilizar la voz costo 0 creditos; el generador Python anclado a frases de la voz permitio 3 renders rapidos; linter 0 errores, 12 fotogramas reales revisados, 10 % de fotogramas casi inmoviles; audio -15.0 LUFS con pico -1.4 dBFS
- **Salió mal / incidencia:** Solapes detectados solo en el render (sello girado contra aviso de voz IA) obligaron a un tercer render; pico inicial -0.9 dBFS; el dato de movil del reel (58,26 %) difiere del articulo (69,34 %) Incidencia: SVG circle: pathLength no es fiable, usar dasharray con la circunferencia explicita; un degradado (background-image) pisa el color de fondo: animar con backgroundImage:'none'; contadores sobre un overlay fallan el contraste del linter: animar el elemento base
- **Regla candidata:** Para reels derivados de un video horizontal ya aprobado, reutilizar la voz y el guion y reconstruir solo el visual (candidata: falta una segunda pieza que lo confirme)
- **Herramientas:** hyperframes 0.8.162, ffmpeg, self_eval.py, motion_energy.py

### 2026-11-08 · caso-migracion-01 · guille

- **Qué se hizo:** Se documentó en errores-conocidos la sección 9: versión vertical 1080x1920 recompuesta de un video de blog (zona segura, reglas de reordenado, ajuste de ancho, contraste, normalización a -15,5 LUFS, costo cero de créditos).
- **Salió bien:** El render vertical de 39 s quedó con 1 solo tramo quieto (el fundido final), -15,5 LUFS y pico -1,5 dBFS, y se publicó en cuatro canales.
- **Salió mal / incidencia:** El primer render salió a -18 LUFS y hubo que normalizarlo; un titular de 971 px se salía de su contenedor de 960 y un tilde inactivo tenía contraste 2,07:1; ambos detectados por hyperframes check y corregidos.
- **Regla candidata:** ninguna
- **Herramientas:** HyperFrames 0.8.162, ffmpeg loudnorm

### 2026-11-08 · caso-fuentes-motion-01 · guille

- **Qué se hizo:** v1.5.0: se analizaron en solo lectura 13 fuentes de motion graphics y video con IA (12 repos/webs; el hilo de Reddit estaba bloqueado) con informe por fuente (references/analisis-fuentes/14). Se integraron como candidato 4 scripts propios (storyboard_lint, sync_audit, frame_compare, align_script), 4 referencias (sound-design, recrear-referencia, motion-recetas-y-camara, narracion-y-demos), 2 plantillas, compuertas en visual-qa, production-workflow 11 y errores-conocidos 10; HANDSHAKE, NOTICE y UPDATE-LOG al dia; V011 anonimizada (nombre de producto del cliente) y publicada junto con V010.
- **Salió bien:** Cuatro lectores en paralelo sacaron notas profundas con licencia real de cada repo; selftest 40/40 con 5 pruebas nuevas sinteticas; el escaner de privacidad detecto un termino privado en entradas ajenas antes de publicar; los 4 scripts nuevos encontraron sus propios defectos en una prueba sintetica antes de cerrarse (demasiados golpes falsos, caracteres que rompen la consola de Windows, fusion de una palabra de mas).
- **Salió mal / incidencia:** El hilo de Reddit no se pudo leer (bloqueo de red; no se eludio). Tres de los cuatro lectores toparon con el limite de uso de 5 horas y hubo que reanudarlos. Todo lo nuevo esta verificado solo con material sintetico: umbrales de las fuentes sin calibrar con material real, sync_audit sin musica densa, frame_compare sin video natural. Los conflictos con motion-doctrine (movimiento ocioso, deriva de camara) siguen sin resolver. Incidencia: Un archivo de memoria sin publicar de otra sesion traia un nombre de producto de cliente y bloqueaba publish_job; se anonimizo con el visto bueno de Guille.
- **Regla candidata:** Antes de renderizar una pieza por codigo, validar el plan en tabla con storyboard_lint.py: un defecto visto en el plan cuesta un segundo, no 4-20 minutos (candidata: falta una pieza real)
- **Herramientas:** no indicadas

### 2026-11-09 · caso-fuentes-motion-01 · guille

- **Qué se hizo:** v1.5.1: con la aprobacion de Guille se instalo Kokoro (kokoro-onnx 0.6.1, entorno fuera del repo, modelos de la release oficial) y se escribio scripts/voz_local.py (guion -> voz.wav + tiempos por palabra + SRT, cache por hash); scripts/glitch_scan.py (flashes, pops, fotograma 0, congelados, bucle); align_script lee cifras en espanol; biblioteca CC0 de 109 efectos en assets/sfx-cc0; se leyeron lemo-opuscar y mg-styles-15 (rubrica de 7 ejes, compuertas de render roto, resolucion y audio tras el codec); en HyperFrames 0.8.162 se verifico el MOV con alfa real y el flujo 240 fps + tmix. Selftest 43/43 (44/44 con --voz).
- **Salió bien:** La voz de Kokoro corre en CPU a ~1x el tiempo del audio y Whisper la entiende (matchRate 0.94-0.96); la cache por hash evita regenerar; el MOV con alfa de HyperFrames salio transparente de verdad (alfa 0 en la esquina); las pruebas de los scripts nuevos encontraron un defecto real antes de cerrar (la pausa [pause] en su propia linea se perdia).
- **Salió mal / incidencia:** No se pudo oir la voz de Kokoro (solo medida con Whisper) ni confirmar la licencia del modelo (Hugging Face no respondio); la palabra bot en un texto en espanol se pronuncio de forma que Whisper entendio voto; el efecto visual del motion blur por 240 fps + tmix no se verifico; los umbrales de los scripts siguen sin calibrar con material real; earshot no se instalo por decision. Incidencia: La primera llamada a transcribe_words con python -I no encuentra faster-whisper (el modo aislado ignora el site-packages del usuario): usar python normal para esos scripts, -I solo para los que no lo necesitan.
- **Regla candidata:** Una voz generada por IA se valida re-transcribiendola con Whisper y comparando con el guion (matchRate), y se escribe como suena toda palabra en otro idioma (candidata: falta una segunda pieza)
- **Herramientas:** no indicadas

### 2026-11-14 · caso-fuentes-video-02 · guille

- **Qué se hizo:** v1.6: se leyeron (solo lectura, ninguna instalada) cinetic (principal), product-film, html-demo, buildfast-skills (generative-film, motion-studio) y taste-skill, todas MIT; se anadio references/direccion-y-revision.md (plan de tiempo con porcentajes, tratamiento con prueba del competidor y accion central, estandar con numeros, revision en dos pasadas, lentes y refutador, clases de defecto), assets/critics/ (5 lentes), tratamiento-template y brand-producto-template, scripts/verify_entrega.py (verifica el entregable decodificando) y scripts/music_edit.py (mapa por compas y corte de musica en compases), y secciones nuevas en production-workflow 12, narracion-y-demos 7 (demo HTML funcion pura de t), story-design 12, motion-recetas 10, errores 11 y visual-qa. Selftest 45/45.
- **Salió bien:** Los dos scripts nuevos se probaron con material sintetico y fallan donde deben (fondo, duracion y bucle con salto en verify_entrega; compases fuertes y duracion exacta en music_edit); el analisis dice lo que NO se leyo (28 referencias de cinetic) y lo que se rechaza (gusto de la casa, Remotion, -14 LUFS fijo, nunca musica generada).
- **Salió mal / incidencia:** Nada del proceso nuevo (plan de tiempo, tratamiento, lentes, refutador) se corrio con una pieza real, asi que los umbrales de cinetic siguen sin calibrar; no se oyo ningun empalme de music_edit; el volumen -14/-16 queda como decision de Guille; tres heredocs largos fallaron en el shell y hubo que escribir los textos con la herramienta de escritura. Incidencia: Un heredoc de bash con mucho texto en espanol y comillas invertidas falla con unexpected EOF en esta herramienta: escribir los archivos con Write y aplicarlos con un script de Python.
- **Regla candidata:** Un revisor distinto debe intentar refutar cada P0/P1 antes de que alguien lo arregle; las prohibiciones de la marca no se rebajan por breves (candidata: falta una pieza real)
- **Herramientas:** gh api (lectura), ffmpeg, numpy, selftest.py

### 2026-11-22 · caso-redes-02 · guille

- **Qué se hizo:** Dos videos de motion graphics sin video grabado para el mismo articulo: largo horizontal de 3:17 y corto vertical de 33,8 s, con texto cinetico palabra a palabra, un objeto vectorial por frase, alternancia claro y oscuro, voz grabada por el usuario mejorada con ffmpeg y musica externa generada por IA. Antes se analizaron 4 videos de referencia en modo estilo, se escribio el plan (tratamiento, guion, storyboard validado) y se hicieron versiones provisionales con voz local. El usuario pidio limpiar el registro del texto (menos coloquial) y el guion final se le dio para grabar.
- **Salió bien:** Flujo voz grabada -> mejorar_voz.py -> align_script (matchRate 0,99 y 1,00 con la grabacion real) -> render -> mezcla con musica extendida por compases quedo reutilizable (CAMBIAR-VOZ-Y-MUSICA). Paquete PARA-SUBIR con textos, capitulos con tiempos reales y lista de comprobacion con hashes. verify_entrega y glitch_scan sin fallos. El usuario aprobo ambos videos.
- **Salió mal / incidencia:** Los creditos de generacion de voz y musica de la cuenta estaban agotados (8 de 45.000), asi que se cambio el plan a voz y musica del usuario; las sesiones ejecutoras en modo -p no exponian las herramientas MCP de generacion, aunque el conector figuraba conectado. storyboard_lint marco 4 planos de 8 a 9 s en rojo porque el usuario habla mas pausado que la voz local estimada; no se partieron. Un primer encargo del corto salio con voz provisional porque la voz del usuario llego despues de que el ejecutor leyera el encargo. Incidencia: frame_probe con --span y --n entrego etiquetas de tiempo erroneas (0,00 s repetido) y un muestreo de fotogramas vacios que parecio un fallo del video; las hojas de contacto de video_understand mostraron que el video estaba bien. La cola de cierre y las duraciones salieron mas cortas o largas que lo estimado porque la cadencia del locutor cambia el tiempo.
- **Regla candidata:** Antes de planear voz o musica de pago, consultar el saldo con account_balance y confirmar que el ejecutor tiene las herramientas; si el usuario graba su voz, entregarle el guion final cerrado antes de producir, para no regrabar ni re-renderizar.
- **Herramientas:** HyperFrames, Kokoro, ffmpeg, mejorar_voz.py, align_script.py, verify_entrega.py

### 2026-11-24 · caso-video-blog-02 · guille

- **Qué se hizo:** Video explicativo de blog (16:9 y 9:16) producido con voz local Kokoro, QA de cortes, movimiento, LUFS y fotogramas; aprobado por el usuario
- **Salió bien:** Voz local sin gastar creditos; ejecutor delegado con encargo sellado y QA del orquestador
- **Salió mal / incidencia:** Con 7 reglas la lista de la plantilla vertical se solapa con los subtitulos (arreglado solo en la pieza); Whisper oye mal palabras de la frase legal
- **Regla candidata:** La plantilla vertical debe admitir 7 nodos en la lista sin solapar subtitulos
- **Herramientas:** no indicadas

### 2026-11-30 · caso-reel-03 · guille

- **Qué se hizo:** Reel 9:16 de 2:00 que combina un screen recording (protagonista) con un video de persona hablando: persona recortada en alfa con rembg solo en sus tramos (22,5 s), voz en off sincronizada con los pasos de la herramienta, subtitulos por frase, tarjeta CTA y musica IA del usuario mezclada 16 dB bajo la voz (-16 LUFS). v2 aprobada tras agrandar la pantalla y bajar subtitulos.
- **Salió bien:** rembg ya instalado bastó para el alfa sin servicios de pago; reutilizar alfa, voz y timeline hizo la v2 en ~20 min; anadir_musica.py dejó la mezcla en un comando
- **Salió mal / incidencia:** v1 con la pantalla de la herramienta pequena (~40 % vacio) por respetar zonas seguras: el usuario prefirio pantalla grande y subtitulos abajo; el ejecutor marco pasos tarde y no leyo la nota de musica anadida al encargo a mitad de trabajo Incidencia: la terminal que lanzo el ejecutor murio con codigo 255 y el proceso hijo siguio vivo; el vigilante se cayo y hubo que rearmarlo varias veces
- **Regla candidata:** en tutoriales de screen recording vertical, la captura debe ocupar ~90 % del ancho aunque los subtitulos invadan la zona de interfaz (1 caso)
- **Herramientas:** hyperframes, rembg, ffmpeg (Shotcut), faster-whisper, verify_entrega.py, anadir_musica.py

### 2026-12-11 · caso-grupo-agro-01 · guille

- **Qué se hizo:** Reel 9:16 de 22.6 s animado desde 5 páginas de Canva reconstruidas por capas con HyperFrames; entregado en dos variantes (zona segura y posiciones originales)
- **Salió bien:** Capas con assets originales y textos recortados de la exportación: fidelidad alta (diferencia media 1-3 niveles). Entregar las dos variantes dejó elegir: se aprobó la de posiciones originales
- **Salió mal / incidencia:** La variante de zona segura, presentada como principal, perdió contraste y aire al mover bloques de texto; no fue la elegida. Se siguió con QA y arreglos cuando el usuario ya daba la pieza por buena
- **Regla candidata:** Con un diseño ya aprobado, la versión principal respeta sus posiciones; la de zona segura se ofrece como alternativa explicando qué tapa la interfaz. Mostrar el video al usuario antes de lanzar más rondas de QA o arreglos
- **Herramientas:** Canva MCP (lectura y exportación), HyperFrames, ffmpeg, Pillow

### 2026-12-26 · banco-pruebas-effectcraft · guille

- **Qué se hizo:** Animacion de prueba de 5 s (1080x1080, formas, texto y keyframes) creada por MCP en EffectCraft, exportada a H.264 con su CLI y abierta en la ventana de la app.
- **Salió bien:** El MCP crea composicion, capas y keyframes sin interfaz; el CLI exporta a MP4; verify_entrega confirmo duracion, BT.709 y color. Aprobada por el usuario como prueba.
- **Salió mal / incidencia:** El ritmo no se valido en tiempo real. EffectCraft es alfa y no se comparo con HyperFrames en una pieza real. No sirve para cortar ni subtitular: es de motion graphics. Incidencia: Para trabajar en la ventana: la opcion AI-MCP de las apps Craft viene apagada (flags.toml) y sin ella el lanzador no muestra el interruptor de agentes. verify_entrega.py necesita numpy: se corrio con el Python del entorno de Kokoro. La exportacion dejo una carpeta temporal vacia .effectcraft-cleanup-*.
- **Regla candidata:** ninguna
- **Herramientas:** EffectCraft 0.27.0 (MCP), ffprobe, verify_entrega.py

### 2026-12-26 · caso-reel-04 · guille

- **Qué se hizo:** Reel 9:16 de 37,7 s rehecho como motion con un objeto protagonista 3D (muestra de 12 s y luego completo), aprobado; estilo anotado como preferencia por defecto (references/estilo-motion-preferido.md, enlazado desde SKILL.md) y video guardado como V015
- **Salió bien:** Aprobar una muestra de ~12 s antes del video completo; una sola ventana que continúa; 0 fotogramas casi inmóviles de 1130; verify_entrega, hyperframes check y transcripción contra el guion sobre el MP4 final
- **Salió mal / incidencia:** La primera versión se rechazó por genérica (misma plantilla, fondos planos, sin cámara); 240 fps + tmix dejó copias fantasma; titular final encima del inicio, botón diminuto, texto fuera de tarjeta y música tapando la voz, corregidos antes de entregar. Audio y zonas seguras sin confirmar en teléfono
- **Regla candidata:** Cuando el usuario pide animación más profesional, rehacer solo las primeras escenas como muestra de estilo y esperar aprobación antes del video completo (candidata: una sola pieza)
- **Herramientas:** HyperFrames 0.8.162, ffmpeg (Shotcut), sfx-cc0, motion_energy.py, verify_entrega.py, faster-whisper

### 2026-12-26 · banco-pruebas-videos-diseno · guille

- **Qué se hizo:** QA fotograma a fotograma de 12 análisis de videos de animación y de sus 12 pruebas en EffectCraft; referencia nueva principios-animacion.md, EffectCraft documentado en engines-future.md y video guardado como V016
- **Salió bien:** Volver al video ampliando la línea de tiempo del autor destapó errores que el análisis y la prueba compartían; la comparación sin/con gustó al usuario
- **Salió mal / incidencia:** 5 de 12 análisis tenían un error u omisión de fondo y 4 de 12 pruebas los heredaron; no se oyó ni se vio en tiempo real Incidencia: El usuario aprobó las pruebas mientras se corregían: se restauró la versión aprobada (igual por hash) y lo corregido quedó aparte
- **Regla candidata:** Antes de corregir una pieza ya entregada, releer el encargo por si fue aprobada; la corrección va en carpeta aparte y nunca encima
- **Herramientas:** Claude Code, ffmpeg, EffectCraft 0.27.0 (CLI)

### 2026-12-26 · banco-pruebas-videos-edicion · guille

- **Qué se hizo:** QA de 8 análisis de videos de edición y de 16 pruebas cortas en FilmCraft; referencia nueva gramatica-cortes.md, FilmCraft documentado como probado en piezas cortas y abierto, y EffectCraft como motor prioritario para motion graphics por decisión del usuario
- **Salió bien:** Contar de nuevo en cuántos videos sale cada técnica bajó una de regla a candidata; repetir las comprobaciones de la tabla de motores destapó dos afirmaciones falsas (reencuadre automático y transcripción)
- **Salió mal / incidencia:** 2 de 16 pruebas fallaban: una tapaba el efecto con la voz y otra cambiaba tres cosas a la vez; están rehechas aparte. Nada se oyó ni se vio en tiempo real, y no hay pieza real en FilmCraft ni en EffectCraft
- **Regla candidata:** En una comparación sin/con cambia una sola cosa y nada debe tapar lo que se compara
- **Herramientas:** Claude Code, FilmCraft 0.21.1 (CLI), ffmpeg (medir)

### 2026-12-26 · banco-pruebas-audio · guille

- **Qué se hizo:** v1.7: sub-skills video-voz, video-musica y video-efectos; scripts voz.py, musica.py, musica_claude.py y efectos.py; la skill de video las llama sola y pasa por contenido-sin-slop; voz_local en latino y Whisper con es
- **Salió bien:** Orden de voces y de musica reproducido desde scripts y logs; revisar de musica detecta en la pieza real de ACE-Step la cola muda y el pico; 6 pruebas de audio pasan sin generar sonido
- **Salió mal / incidencia:** Por pedido del usuario no se genero audio: voz.py, musica.py ace, --corregir y musica_claude.py quedan sin probar; las muestras de voz no usaron semilla y no se pueden repetir identicas
- **Regla candidata:** ninguna
- **Herramientas:** Claude Code, ffmpeg (solo medir), audio.cpp (solo ayuda), Python

### 2026-12-26 · banco-pruebas-audio-reel · guille

- **Qué se hizo:** Reel de prueba de 13 s con motion en EffectCraft, voz, dos musicas y efectos; dos versiones medidas. Rama aporte sin publicar.
- **Salió bien:** verify_entrega, self_eval, glitch_scan y motion_energy pasan; loudness -16 LUFS. selftest 52/54 (fallan yt-dlp y fitz, ajenas).
- **Salió mal / incidencia:** Cinco scripts de QA sin numpy en el Python del sistema (corregido con _entorno.py). No hay script de mezcla de voz, musica y efectos. EffectCraft no ve la tipografia de marca y no se advierte. Audio sin oir.
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-audio-reel · guille

- **Qué se hizo:** mezclar.py: mezcla voz, música y efectos sobre el video, con aviso de tramos donde la voz no sobresale y SRT desplazado
- **Salió bien:** mismas medidas o mejores que la mezcla improvisada; selftest 57/59 (dependencias ausentes); QA de otra IA
- **Salió mal / incidencia:** dos palabras siguen sin reconocerse en la pieza de prueba; nadie ha oído las mezclas
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-qa-remoto · Codex

- **Qué se hizo:** QA parcial del comando remoto y cotejo de voz con el guion
- **Salió bien:** Dos trabajos cortos llegaron con hash y las pruebas sinteticas detectan texto adicional y silencio
- **Salió mal / incidencia:** Argumentos libres de motores sin aislamiento; no publicar hasta corregir y probar
- **Regla candidata:** ninguna
- **Herramientas:** Python, ffmpeg, SSH, Whisper

### 2026-12-26 · banco-pruebas-remoto · guille

- **Qué se hizo:** remoto.py: voz, musica y render en un segundo equipo, con entrega automatica; la skill revisa si el equipo esta activo antes de trabajar en local
- **Salió bien:** Ida y vuelta real en los 11 motores; tras las guardas, repetidos ffmpeg, HyperFrames, Shotcut, EffectCraft y voz
- **Salió mal / incidencia:** La primera version abria ventanas y no traia el resultado sola; la revision hallo argumentos que podian escribir fuera de la carpeta del trabajo y Chatterbox inventando frases Incidencia: No probados: piezas largas, reinicios ni musica y mezcla tras las guardas; no es una frontera de seguridad
- **Regla candidata:** ninguna
- **Herramientas:** remoto.py, OpenSSH, Shotcut, EffectCraft, HyperFrames

### 2026-12-27 · caso-reel-02 · guille

- **Qué se hizo:** Video educativo 9:16 de 51.6 s rehecho y aprobado para subirlo (V017); se llevó a la skill el arreglo del render HyperFrames remoto y el estado alerta de la voz
- **Salió bien:** Aprobación general del usuario. Voz, música, render y mezcla en el equipo remoto; en la laptop solo montaje y revisiones. Pruebas de remoto y voz 17/17 y una prueba real de la alerta
- **Salió mal / incidencia:** El primer render remoto se canceló al codificar y la voz buena con aviso de Whisper salía como fallo sin entregar archivos; ambos corregidos. selftest completo sin correr (renderiza en la laptop); la voz y la música solo las oyó el usuario, que no comentó la voz
- **Regla candidata:** ninguna
- **Herramientas:** HyperFrames, Qwen, Kokoro, ACE-Step, ffmpeg, Whisper, remoto.py

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
| *cut-the-curve* solo para elementos sueltos; push con contacto para páginas a sangre completa | banco-pruebas-video | candidata (una sola pieza; aprobada solo para esa) |
| Empuje de cámara con/sin: preferencia estética | caso-reel-01 | **sin decidir** (aprobar la pieza ≠ elegir variante) |
| Carve de música (`carve_music.py`) frente a EQ estático / «No sidechain» | caso-reel-01 (no había voz) | abierta: necesita una pieza con voz en off y escuchar 3 versiones |
| Heurística «seco vs gradual/animado» (dominancia del salto ≥ 2.5) | banco-pruebas-video | candidata: validar con metraje real |
| Palabras cortas (the/of/and) en pantalla 0.2–0.4 s parpadean: unirlas a la siguiente | caso-video-02 | candidata (pendiente de feedback del cliente) |
| Filtro `typewriter` del subtítulo de Shotcut (requiere `qtext`) | — | sin probar |
| Procesar 2 reels en paralelo no gana tiempo en 4 núcleos | caso-aprendizaje-reels-01 | sospecha, no medida |
| Al rehacer una pieza rechazada, comparar primero la duración de la voz con la del video y revisar una hoja de contacto del estado heredado antes de tocar el diseño. | caso-reel-02 | candidata |
| Dejar cada pieza con un único archivo sustituible para las variantes del cliente (p. ej. person.png) y un script de render y verificación que repita las mismas métricas. | caso-reel-02 | candidata |
| Antes de generar voz, confirmar con el usuario el estado de producto y plataformas; la web puede estar desactualizada | caso-reel-03 | candidata |
| Con mas de ~40 elementos con degradado o desenfoque en una composicion, usar fondo global y vidrio sin backdrop-filter | caso-video-blog-01 | candidata |
| Para reels derivados de un video horizontal ya aprobado, reutilizar la voz y el guion y reconstruir solo el visual (candidata: falta una segunda pieza que lo confirme) | caso-video-blog-01 | candidata |
| Pasar todas las comprobaciones automáticas y la revisión independiente no basta: la queja más repetida de los usuarios es «aburrida» y ninguna métrica la detecta; el revisor debe contestar siempre «¿dónde se aplana?» | 13 fuentes (huashu-motion, video-director) — **no visto aún en nuestras piezas** | candidata |
| Antes de renderizar, validar el plan en tabla con `storyboard_lint.py`: un defecto visto en el plan cuesta un segundo, no 4–20 min | 13 fuentes (huashu-art-motion, video-director, take-one) | candidata |
| La autoevaluación infla ~10 puntos: manda la puntuación independiente | huashu-art-motion | candidata |
| Una sincronía alta entre sonido y imagen con música densa no demuestra nada: compararla siempre con el azar (`sync_audit.py`) | earshot | candidata (verificada solo con audio sintético) |
| Antes de renderizar una pieza por codigo, validar el plan en tabla con storyboard_lint.py: un defecto visto en el plan cuesta un segundo, no 4-20 minutos (candidata: falta una pieza real) | caso-fuentes-motion-01 | candidata |
| Una voz generada por IA se valida re-transcribiendola con Whisper y comparando con el guion (matchRate), y se escribe como suena toda palabra en otro idioma (candidata: falta una segunda pieza) | caso-fuentes-motion-01 | candidata |
| Un revisor distinto debe intentar refutar cada P0/P1 antes de que alguien lo arregle; las prohibiciones de la marca no se rebajan por breves (candidata: falta una pieza real) | caso-fuentes-video-02 | candidata |
| Antes de planear voz o musica de pago, consultar el saldo con account_balance y confirmar que el ejecutor tiene las herramientas; si el usuario graba su voz, entregarle el guion final cerrado antes de producir, para no regrabar ni re-renderizar. | caso-redes-02 | candidata |
| La plantilla vertical debe admitir 7 nodos en la lista sin solapar subtitulos | caso-video-blog-02 | candidata |
| en tutoriales de screen recording vertical, la captura debe ocupar ~90 % del ancho aunque los subtitulos invadan la zona de interfaz (1 caso) | caso-reel-03 | candidata |
| Con un diseño ya aprobado, la versión principal respeta sus posiciones; la de zona segura se ofrece como alternativa explicando qué tapa la interfaz. Mostrar el video al usuario antes de lanzar más rondas de QA o arreglos | caso-grupo-agro-01 | candidata |
| Cuando el usuario pide animación más profesional, rehacer solo las primeras escenas como muestra de estilo y esperar aprobación antes del video completo (candidata: una sola pieza) | caso-reel-04 | candidata |
| Antes de corregir una pieza ya entregada, releer el encargo por si fue aprobada; la corrección va en carpeta aparte y nunca encima | banco-pruebas-videos-diseno | candidata |
| En una comparación sin/con cambia una sola cosa y nada debe tapar lo que se compara | banco-pruebas-videos-edicion | candidata |
