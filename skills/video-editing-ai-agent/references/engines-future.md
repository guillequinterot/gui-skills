# Motores nuevos y futuros

Estado de todos: **`not_configured`**, salvo EffectCraft y FilmCraft (abajo). No prometas capacidades. Para activar uno: (1) cumplir su checklist, (2) probarlo en un proyecto real, (3) registrar `engine-verify` con evidencia en el log y cambiar su estado aquí y en `scripts/handshake.py`.

Contrato común: todo motor recibe el **EDL neutro** (`assets/edl-schema.json`) y devuelve artefactos + `RESULT`. Traducir el EDL → formato del motor; nunca perder el copy oficial ni las reglas de marca.

## EffectCraft (ArtCraft): motor prioritario para motion graphics
- **Decisión del usuario (2026-12-26), tras ver las pruebas cortas:** «a nivel de motion graphics brutal 10 de 10 queda como prioritario en ese tipo de videos». La edición sigue con FilmCraft o Shotcut, HyperFrames y ffmpeg, y el motion de EffectCraft se monta encima. HyperFrames sigue disponible para lo que dependa de HTML/CSS, plantillas o series con variables, y para lo que EffectCraft aún no tenga probado.
- **Qué es:** motion graphics por claves, parecido a After Effects. Versión probada: 0.27.0 (**alfa**), Windows. Meta del usuario: pasar sus videos a la suite Craft; **ningún motor actual se retira** hasta que una prueba revisada lo demuestre.
- **Probado (2026-12-26, sin ventana):** los 12 principios de animación a 1080×1080 y 24 fps, con `effectcraft-cli script guion.jsx --empty` y `render --format h264`. Formas, trazados animados, curvas por influencia, emparentado, mates, *trim*, *roving*, Eco, Ondulación, CC Bend It y Abombar. Receta y trampas: `principios-animacion.md` §3.
- **Sin probar:** una pieza real 9:16 con voz, música y 3D; el estilo de `estilo-motion-preferido.md` (vidrio, cámara, grano, desenfoque por velocidad); audio; subtítulos; editor de gráficos, pluma y papel cebolla de la ventana.
- **También probado (2026-12-26), en clips de 3 a 5 s:** destello, tarjeta de sección, antes y después, y anotaciones que se dibujan (*trim* en trazos abiertos: mejor que FilmCraft). Suma pistas de audio, pero no baja la música sola bajo la voz.
- **Sigue pendiente:** la primera pieza real. Conviene empezar por una muestra de 10–12 s, pasar `verify_entrega.py` y compararla con HyperFrames en aspecto y tiempo de trabajo.

## FilmCraft (ArtCraft): probado en piezas cortas, abierto
- **Qué es:** editor de video por pistas, parecido a Premiere. Versión probada: 0.21.1 (**alfa**), Windows, sin ventana. **Abierto:** el usuario quiere probarlo con videos reales antes de decidir. No sustituye a Shotcut, HyperFrames ni ffmpeg.
- **Uso:** `filmcraft-cli --data-dir <carpeta> mcp` (herramienta `command_run {id, params}`) o `filmcraft-cli --data-dir <carpeta> run guion.jsonl`. Repetir un guion dio la misma imagen y el mismo nivel de audio. Con `--data-dir` propio no toca los datos de la app.
- **Probado (16 piezas de 6 a 12 s y pruebas sueltas):** cortar, J y L, fundidos, zoom, texto, formas, color y LUT, velocidad sin cambiar el tono, mezcla, bajada de música bajo la voz, sonoridad al exportar (−30,5 → −16,0 LUFS), ruido de voz, subtítulos SRT/VTT, ProRes 4444 con alfa, GIF, `auto_reframe` a vertical (1 toma) y archivos AV1, VP9, HEVC y de fps variable. Un video real de 10 min entró y salió en sincronía en el tramo exportado (15 s desde el minuto 9).
- **No puede (comprobado):** transcribir por línea de comandos (sigue haciendo falta `transcribe_words.py`); quitar pausas sin transcripción; abrir proyectos `.mlt`; renderizar HTML/CSS; dejar abierto un trazado.
- **Más lento:** exportar 1080p tarda entre 2 y 3 veces lo que ffmpeg (medida orientativa).
- **Trampas:** `transcript.removePauses` conserva `keepSeconds` **a cada lado** del corte. La bajada automática empieza 0,8 s antes de la voz: deja al menos 1 s de música sola. En `essentialSound`, marca la voz como `dialogue` y la música como `music` antes de `generateDucking`.
- **Sin probar:** una pieza real de principio a fin, escucharla, retocar el `.fcproj` en la ventana, abrir su EDL, XML u OTIO en otro programa, exportar 10 min completos, trabajar en lotes y un archivo real de celular.
- **Para decidir:** montar un video real con voz y música, pasar `self_eval.py` y `verify_entrega.py`, y que el usuario lo escuche y retoque el proyecto en la ventana.

## CapCut
- Vía conocida: `pyJianYingDraft` genera borradores (visto en video-shotcraft, `jianying-export.md`): pistas de video por plano, BGM/SFX separados y pistas de texto; exporta una "plate" sin subtítulos/SFX y monta tablas de planos/subtítulos/SFX.
- Limitaciones documentadas: verificado solo en **Mac + CapCut 11.2**, Windows sin verificar; CapCut cifra el borrador de forma irreversible; cerrar CapCut antes de instalar el borrador; los movimientos internos quedan "horneados". Regla de microsegundos: redondear cada borde por separado antes de restar.
- Checklist de activación: versión de CapCut instalada, ruta de drafts, probar un borrador de 1 clip + 1 texto, abrirlo en la app, registrar resultado.

## Canva
- En el entorno del usuario hay un conector Canva (tools `mcp__...canva` como generate/edit/export/resize design, upload asset). Aún no probado para video con esta skill.
- Checklist: conector autenticado, confirmar si edita video/animación o solo diseño estático; probar subida de asset + export de un Reel corto; registrar límites (duración, animaciones).

## Premiere Pro
- Rutas candidatas: exportar EDL CMX3600 / FCPXML desde el EDL neutro (importable), o scripting ExtendScript/UXP (ver skill `adobe-suite` del usuario).
- Checklist: versión de Premiere, método de importación, probar una secuencia de 3 clips con 1 texto y 1 transición; verificar que el color/velocidad se conservan.

## After Effects
- Ruta candidata: JSX (ExtendScript) para crear composiciones, capas de texto, keyframes y exportar por Media Encoder/aerender (skill `adobe-suite`, MCP Illustrator/Adobe si aplica).
- Checklist: aerender disponible, plantilla de comp, mapeo de easing cúbico a keyframes de influencia/velocidad, probar una comp de 5 s.

## Cómo añadir un motor (procedimiento)
1. Crear `references/engine-<nombre>.md` (instalación, flujo, trampas, render/export).
2. Añadir sonda en `scripts/handshake.py` (`future_engines.<nombre>`).
3. Extender `scripts/export_agent.py` (`--engine <nombre>`) y `assets/agent-template.md`.
4. Probar con un proyecto real → `log_update.py --kind engine-add`, luego `engine-verify`.
5. Actualizar la tabla de motores en `SKILL.md` y el `HANDSHAKE.md` de la skill (si el usuario usa Obsidian, también su matriz multiplataforma).
