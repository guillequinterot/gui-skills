# Videos aprobados por el usuario

> Vista generada por `scripts/save_approved.py` (fuente de verdad: `videos-aprobados.jsonl`). Cada entrada lleva la **cita textual** con la que el usuario aprobó. Una receta es una **recomendación que nombra su origen**, no una orden; lo «sin decidir» no es una preferencia. No editar a mano.

## V001 · Reel caso-reel-01 · 2026-10-16

- **Pieza:** Reel Instagram 9:16: obra de rotulacion de una gasolinera de un cliente de caso-reel-01 (8 fotos + 1 video + musica, sin voz) · 1080x1920 · 29.9 s · ruta `musica-al-compas` · motor hyperframes 0.8.162 (+ ffmpeg de Shotcut) · proyecto `<carpeta-del-proyecto>/caso-reel-01`
- **Mensaje:** Una empresa de rotulacion instala la rotulacion completa de una gasolinera, de las letras con LED a la marquesina terminada.
- **Aprobado por usuario:** «Está excelente está bien así en inglés y está perfecto sólo nos falta al final este cta con esta info // Genial el video no hagamos más nada esto fue un test (Guille, 2026-10-16; el CTA pedido se añadió después y la v3 quedó verificada)»
- **Aprobado explícitamente:** textos en ingles, descriptivos y sin promesas (propuestos por la IA, aprobados sin cambios); estructura resultado > proceso > alcance > tension > drop > funcion > CTA; diseno: tarjetas con foto y fondo desenfocado teñido de marca, push entre paginas, texto en mascara, muro de fotos en el drop; cierre con el CTA tomado de la captura de su Instagram: logo, barra de color de marca, llamado a pedir presupuesto, correo, telefono y web en mayusculas
- **Sin decidir (no usar como preferencia):** con o sin empuje de camara en las fotos: aprobo la pieza sin elegir entre reel_v3_row0 (con) y reel_v3_row1 (sin); la sincronia con la musica solo esta medida (122.0 BPM), no confirmada a oido; derechos de uso de la pista de musica usada y permiso del cliente para mostrar la marca de la gasolinera si se publica
- **Estructura:** S1 hero de la marca a sangre completa (0-4 s) > S2 video de letras LED en tarjeta (4-7.9) > S3 tres palabras con tarjeta (alcance: marquesina / surtidores / todo el sitio) (7.9-13.8) > persianas que cierran en el valle de la musica (13.8-15.8) > S5 drop: muro de 3 filas de fotos + titular de branding (15.8-21.7) > S6 titular «visto desde la carretera» (21.7-25.6) > S7 CTA con datos de contacto (25.6-29.9)
- **Receta:** Rejilla B(n)=q(t0+T*n) con T=0.4918 y t0=0.05 (beat_grid.py, 122 BPM); push de 0.6 s power3.inOut centrado en el tiempo; palabras con cortar-la-curva (salida power4.in 0.3 s, entrada power4.out 0.4 s); lineas con mascara yPercent 115>0; drop = corte duro con destello de 2 fotogramas; persianas scaleY 0>1 en 1.95 s power3.in; filas que entran con power4/expo/power3 y derivan lineales en direcciones alternas; pulso de escala 1.035 de una fila por tiempo; fondos pre-horneados (make_bgs.py); video como hermano en la raiz; render --batch con variable push 1/0; audio data-volume 0.85 + data-fade-out 1.5
- **Medido:** 29.90 s; -15.3 LUFS, pico -1.3 dBFS; hueco 0 % en los 4 push (cut_dip); fotogramas casi inmoviles 71 de 896; render 2m20s-2m40s por version; 24-36 MB a CRF 16; selftest 27/27

**Lo bueno (repetir)**
- Guille lo aprobo sin cambios de diseno ni de textos; el cierre salio de una captura de su Instagram en un solo mensaje
- Fotos horizontales en tarjeta + fondo desenfocado de marca: ninguna foto pixelada; solo la de 4080x3060 a sangre completa
- Verificacion en orden check > snapshot > render > ebur128 > cut_dip > self_eval > motion_energy: cada fallo se vio a tiempo
- Senales ancladas al compas en cada pausa >= 1 s: fotogramas casi inmoviles 189 > 71 de 896 (solo queda el CTA final)
- Render --batch con variables permitio dos variantes comparables con una sola orden (2 m 20 s - 2 m 40 s cada una)

**Lo malo (evitar)**
- Los datos de contacto del CTA se pidieron al final: rehacer la escena y re-renderizar (+5 min). Pedirlos en el brief
- Rejilla de compas por autocorrelacion gruesa (123 BPM) desplazo los cortes hasta 0.2 s: render completo repetido y otro cancelado (~6 min). Medir con beat_grid.py antes del primer render
- Dos tl.set sobre el mismo elemento dejaron una escena fuera de cuadro y check salio en verde: mirar la hoja de contacto de snapshot antes de renderizar
- Un index_v1.html dentro del proyecto dio multiple_root_compositions: guardar versiones fuera de la carpeta de HyperFrames
- Primer diseno con el tercio inferior vacio en 4 escenas (la interfaz tapa 1500+): centrar el contenido a y 800-900
- Un archivo de 36 MB no cabia en el envio (30 MB): hacer una copia ligera con crf 24 y marcarla como vista previa

**Archivos:** `<carpeta-del-proyecto>/hyperframes/index.html`; `<carpeta-del-proyecto>/hyperframes/renders/reel_v3_row0.mp4`; `<carpeta-del-proyecto>/hyperframes/renders/reel_v3_row1.mp4`; `<carpeta-del-proyecto>/storyboard/storyboard_board_v3.jpg`; `<carpeta-del-proyecto>/video-handoff.md`

Etiquetas: reel, instagram, vertical, musica, fotos, sin-voz, gasolinera, hyperframes, cta, motion-graphics

## V002 · Reel caso-reel-02 · qué verificar antes de activar un bot · 2026-10-16

- **Pieza:** Reel de motion graphics (la pieza 1 de la semana 1), version 4 tras rehacer una pieza rechazada · 1080x1920 · 30.0 s · ruta `motion-graphics` · motor hyperframes · proyecto `<carpeta-del-proyecto>/caso-reel-02`
- **Mensaje:** Tres verificaciones (plataforma, parametros, riesgo) antes de activar un bot; el producto del cliente como herramienta de reglas configurables; CTA a WhatsApp
- **Aprobado por usuario:** «Apruebo el video v4. Haz el render final, verifica y déjalo en 07_REVISION sin subir a Drive todavía.»
- **Aprobado explícitamente:** la version 4 del video, con render final verificado, dejada en la carpeta de revision sin subir a Drive todavia (2026-10-16)
- **Sin decidir (no usar como preferencia):** No eligio entre alternativas de movimiento; no escucho/valido aun la sincronia palabra-voz por escrito; web del CTA (dos dominios candidatos del cliente) y WhatsApp sin confirmar; sonoridad ajustada a -15.7 LUFS por remux, no por mezcla en el proyecto
- **Estructura:** Gancho 4.3 s -> 3 pasos con push al compas (verifica / entiende / define) -> capital en tu broker (foto) -> el producto del cliente + chips -> CTA 7.4 s con boton lima
- **Receta:** Voz eleven_v3 con guion aprobado antes de gastar creditos (la voz aprobada, id en el handoff del proyecto), objetos neon de stock Magnific recortados en local, fondo prehorneado, push 0.6 s centrado en compas con contenido llegando dentro de la pagina, subtitulos palabra por palabra, deriva de camara 1.0->1.028 + barrido lima, remux loudnorm + alimiter
- **Medido:** check 0 errores; contraste 62/62; cut_dip max 6.2%; casi inmoviles 54/899; LUFS -15.7; TP -1.8

**Lo bueno (repetir)**
- Linea grafica aprobada del cliente con su logo y Montserrat; check limpio 62/62; huecos de push <=6%; 54 de 899 fotogramas quietos; -15.7 LUFS pico -1.8 dBFS; 0 gasto en recortes

**Lo malo (evitar)**
- Fue la segunda version: el preview de otra IA fue rechazado (voz de 10.8 s en 30 s, escenas encimadas); push en 13.12 y 17.54 aun con hueco 4-6%

**Archivos:** `<carpeta-del-proyecto>/07_REVISION/2026-10/pieza-1-semana-1-vertical-final.mp4`

Etiquetas: caso-reel-02, neon, subtitulos, stock-magnific, voz, motion-graphics

## V003 · Reel caso-reel-02 con una persona del cliente (cambio del cliente) · 2026-10-16

- **Pieza:** La pieza 1 de la semana 1, version cliente-v1 · 1080x1920 · 30.0 s · ruta `motion-graphics` · motor hyperframes · proyecto `<carpeta-del-proyecto>/caso-reel-02`
- **Mensaje:** Mismo video aprobado (V002) con la persona de la escena 5 sustituida por una persona del cliente (directivo), a pedido del cliente
- **Aprobado por usuario:** «Apruebo la versión cliente-v1 con una persona del cliente. Dejá anotado que Codex la suba a Drive 02 - Revisión.»
- **Aprobado explícitamente:** la version cliente-v1 con la persona del cliente en la escena 5 (2026-10-16)
- **Sin decidir (no usar como preferencia):** Subida a Drive pendiente (Codex); autorizacion de uso de imagen de la persona dada por el cliente/usuario, no verificada por escrito
- **Estructura:** Identica a V002; solo cambia la escena 'Tu capital sigue en tu broker' (persona recortada + halo + fichas reubicadas)
- **Receta:** Recorte local de persona con cuadriculado horneado: make_person_cutout.py (flood fill + GrabCut); person.png unico archivo a reemplazar; persona left 290 top 560 width 790; fichas top 770/930; render_and_verify.sh
- **Medido:** casi quietos 54/899; hueco push max 5.2%; -15.7 LUFS; TP -1.8 dBFS

**Lo bueno (repetir)**
- Cambio de persona sin tocar animacion; metricas identicas a V002; cero creditos

**Lo malo (evitar)**
- Dos iteraciones de layout hasta evitar que titular y fichas tapen el rostro

**Archivos:** `<carpeta-del-proyecto>/07_REVISION/2026-10/pieza-1-semana-1-vertical-cliente-v1.mp4`

Etiquetas: caso-reel-02, persona, cambio-cliente

## V004 · Reel caso-reel-02 v2 (frase del preset + persona del cliente) · 2026-10-16

- **Pieza:** OCT-W1-V01-vertical-v2 · 1080x1920 · 32.0 s · ruta `motion-graphics` · motor hyperframes · proyecto `<carpeta-del-proyecto>`
- **Mensaje:** Mismo reel aprobado, con la frase del preset (redaccion A sin cifras) por pedido del cliente y voz regenerada; persona del cliente en la escena 5
- **Aprobado por usuario:** «Los videos aprobados»
- **Aprobado explícitamente:** 2026-10-16
- **Sin decidir (no usar como preferencia):** Sincronia palabra-voz solo medida (no escuchada por el asistente); subida a Drive pendiente (Codex); el cliente pidio el preset ganador con 6 anos de ganancias y se descarto por cumplimiento
- **Estructura:** Igual que V002/V003, retemporizado a la voz nueva (28.0 s): push a B5,B9,B13,B18,B25,B38; video 32 s
- **Receta:** Cambio de guion -> regenerar voz -> captions_from_transcript.py -> reajustar anclajes a compas -> render_and_verify.sh con ganancia de remux calculada
- **Medido:** 75/959 quietos; -15.6 LUFS; TP -2.0; hueco push max 5.2%

**Lo bueno (repetir)**
- Check limpio 62/62; casi quietos 75/959; huecos de push <=5.2%; -15.6 LUFS TP -2.0; cumplimiento: sin promesas de rentabilidad

**Lo malo (evitar)**
- La voz nueva cambio de ritmo y obligo a mover todos los tiempos; remux de ganancia fija dejo -16.2 antes de calcularla

**Archivos:** `<carpeta-del-proyecto>/08_ENTREGA/2026-10/OCT-W1-V01-vertical-FINAL.mp4`

Etiquetas: caso-reel-02, producto-cliente, preset, cambio-cliente

## V005 · Video YouTube horizontal caso-reel-02 (98 s) · 2026-10-16

- **Pieza:** OCT-W1-V01-horizontal-v2 · 1920x1080 · 98.0 s · ruta `motion-graphics` · motor hyperframes · proyecto `<carpeta-del-proyecto>`
- **Mensaje:** Explicacion de 90 s de las tres verificaciones (plataforma, parametros, riesgo) antes de activar un bot, el producto del cliente con preset ajustable y CTA
- **Aprobado por usuario:** «Los videos aprobados»
- **Aprobado explícitamente:** 2026-10-16
- **Sin decidir (no usar como preferencia):** Voz recortada antes de la URL hablada (el TTS leia 'guion'); la web va en pantalla; sincronia no escuchada por el asistente; capitulos de YouTube y miniatura pendientes; subida pendiente
- **Estructura:** Gancho -> hoja de ruta (3 tarjetas) -> paso 1 (lista con ticks) -> paso 2 (sliders vivos) -> paso 3 (medidor) -> capital en tu broker (persona del cliente) -> producto del cliente + preset -> recapitulacion -> CTA
- **Receta:** index.horizontal.template.html + W(frase,clave) para anclar por palabra + musica en bucle de 48 compases (make_music_loop.sh) + movimiento sostenido (sliders que se reajustan, vaiven del medidor, pulsos de borde, paralaje) + render_and_verify.sh
- **Medido:** 381/2939 quietos; -15.5 LUFS; TP -2.0; render 12.7 min a 1080p

**Lo bueno (repetir)**
- Check limpio 77/77; casi quietos bajaron de 38% (v1) a 13% (v2); -15.5 LUFS TP -2.0; cero creditos en musica/stock

**Lo malo (evitar)**
- La v1 tenia 1110 de 2939 fotogramas casi quietos y la primera corrida del script no se detuvo ante un check fallido

**Archivos:** `<carpeta-del-proyecto>/08_ENTREGA/2026-10/OCT-W1-V01-horizontal-FINAL.mp4`

Etiquetas: caso-reel-02, youtube, horizontal, largo

## V006 · Video caso-reel-03 vertical (comparar herramientas) · 2026-10-17

- **Pieza:** Reel vertical 9:16 de 61 s: cuatro criterios para comparar herramientas · 1080x1920 · 61.0 s · ruta `motion-graphics` · motor hyperframes · proyecto `caso-reel-03`
- **Mensaje:** elegir una herramienta de automatizacion comparando activo, plataforma, riesgo y acompanamiento
- **Aprobado por usuario:** «aprobadoooo!»
- **Aprobado explícitamente:** estructura de cuatro criterios con rastreador de pasos; voz + subtitulos palabra por palabra + push al compas
- **Sin decidir (no usar como preferencia):** el usuario aprobo ambos videos con una sola frase tras ver vista previa comprimida
- **Estructura:** gancho > 4 criterios (activo, plataforma, riesgo, soporte) > ninguna es mejor para todos > CTA
- **Receta:** receta del caso: B(n)=0.49+0.6315n; push 0.6 s; voz con offset 0.6 s; subtitulos desde transcripcion
- **Medido:** -15.6 LUFS; pico -2.0; huecos <=5.2 %; 198/1829 casi quietos

**Lo bueno (repetir)**
- las frases con datos de producto se corrigieron empalmando solo 2 frases (~20 cr) en vez de regenerar la voz entera (~122 cr)

**Lo malo (evitar)**
- el guion se escribio con datos de la web desactualizada (producto 'proximamente', una sola plataforma); el usuario corrigio y costo regenerar voz y re-renderizar ~25 min

Etiquetas: caso-reel-03, vertical, voz, comparacion, empalme-de-voz

## V007 · Video caso-reel-03 horizontal (comparar herramientas) · 2026-10-17

- **Pieza:** Video YouTube horizontal de 101 s: cuatro criterios para comparar herramientas · 1920x1080 · 101.0 s · ruta `motion-graphics` · motor hyperframes · proyecto `caso-reel-03`
- **Mensaje:** elegir una herramienta de automatizacion comparando activo, plataforma, riesgo y acompanamiento
- **Aprobado por usuario:** «aprobadoooo!»
- **Aprobado explícitamente:** estructura de 9 escenas con recap de cuatro criterios
- **Sin decidir (no usar como preferencia):** 6 tramos quietos de 0.5-1.8 s en la escena del activo (script dio REVISAR); el usuario aprobo sin pedir mas movimiento; hueco 11.5 % en el corte final sin resolver
- **Estructura:** gancho > 4 criterios > activo > plataforma > riesgo > acompanamiento > recap > ninguna es mejor > CTA
- **Receta:** igual que el vertical; empujes en B(13,25,60,82,112,128,137,147)
- **Medido:** -15.5 LUFS; pico -2.1; 605/3029 casi quietos; script REVISAR

**Lo bueno (repetir)**
- empalme de 2 frases sobre la voz ya aprobada, sin regenerarla

**Lo malo (evitar)**
- mismo error de datos desactualizados que el vertical

Etiquetas: caso-reel-03, horizontal, youtube, voz, comparacion

## V008 · Video horizontal caso-video-blog-01 (explicativo de un articulo, 4:20) · 2026-11-02

- **Pieza:** Video YouTube 16:9 explicativo de un articulo de blog de servicios de diseno web (voz generada con IA) · 1920x1080 · 259.7 s · ruta `motion-graphics` · motor hyperframes · proyecto `caso-video-blog-01`
- **Mensaje:** Que una web se vea vieja no es razon para rediseñarla: cinco senales para rediseñar, cinco casos para no tocarla y que proteger si se rediseña
- **Aprobado por usuario:** «Aprobado»
- **Aprobado explícitamente:** 31 pantallas cortas en vez de 14 largas: cada tema largo se partio en pantallas con visual propio; diseno v2: degradados, vidrio, titulares ligeros con la palabra clave en otro color y mas peso (sin subrayado), grano fino, objeto 3D en vez de personas con gesto negativo
- **Sin decidir (no usar como preferencia):** mas movimiento en los tramos de animacion suave (34 % de fotogramas casi inmoviles): no lo pidio ni lo descarto; sincronia fina de cada animacion con la voz: solo se midio, no la evaluo el usuario en detalle
- **Estructura:** gancho con objeto 3D > si/no > resumen de 3 partes > regla de la fuente > medir (5 cosas + linea base) > 5 senales (1 a 5; la 2 en 3 pantallas) > 5 casos (uno por pantalla) > 3 caminos > 2 casos propios > proteger (5 pasos, uno por pantalla) > guia gratis > cierre con la foto del autor
- **Receta:** Composicion HyperFrames 1920x1080 a 30 fps generada con un script Python y todo anclado a frases de la voz (T/E sobre timing.json); fondo GLOBAL (una capa de color + 2 degradados radiales que derivan, cambiados con tl.set bajo el barrido) en vez de uno por escena y sin backdrop-filter, porque el lint avisaba de 121 elementos pesados (riesgo de fotogramas negros); tarjetas de vidrio sin desenfoque con brillo que las cruza; titulares Poppins Light con enfasis ExtraBold; grano SVG fino contra las bandas; transiciones por barrido lima+negro de 0.5 s; render --workers 4 en 21 min 44 s; audio por remux con volume +2.8 dB y alimiter 0.84 (de -17.8 a -15.1 LUFS)
- **Medido:** 259.7 s; 1920x1080 30 fps; -15.1 LUFS, pico -1.3 dBFS; hyperframes check 0 errores y 80/80 contraste; fotogramas casi inmoviles 2678 de 7790; render 21 min 44 s; 94 MB

**Lo bueno (repetir)**
- Pantallas cortas con visual propio en vez de pocas largas
- Fondo global y sin desenfoque: ningun fotograma negro en el render, los fotogramas reales coinciden con las capturas de diseno
- Objeto 3D generado con IA en la paleta de la marca reemplazo la foto de una persona preocupada sin gastar stock

**Lo malo (evitar)**
- Una version de render cuesta 21 min 44 s: no se puede iterar; pedir la aprobacion del diseno con capturas antes del render
- 34 % de fotogramas con movimiento solo suave (tramos largos al final de los casos propios y en el cierre)
- El trabajo anterior se corto por el limite de gasto mensual de la organizacion y dejo el video sin renderizar ni empaquetar

Etiquetas: horizontal, youtube, voz, motion-graphics, diseno-v2, 3d, vidrio

## V009 · Reel vertical caso-video-blog-01 (v2, 49 s) · 2026-11-03

- **Pieza:** Reel de Instagram y Short de YouTube (mismo MP4) que resume un articulo de blog de servicios de diseno web, voz generada con IA · 1080x1920, 49.2 s · 49.2 s · ruta `motion-graphics` · motor hyperframes · proyecto `caso-video-blog-01`
- **Mensaje:** Que una web se vea vieja no es razon para rediseñarla: redisenala solo si se cumplen cinco senales, y hay una guia gratis
- **Aprobado por Guille:** «Apruebo el reel»
- **Aprobado explícitamente:** Redisenado en el diseno v2 (degradados, vidrio, titulares ligeros con palabra clave en color sin subrayado, recortes, objeto 3D); sin personas con expresion negativa; misma voz del reel v1 (0 creditos); 11 pantallas con movimiento propio
- **Sin decidir (no usar como preferencia):** Sincronia fina de cada animacion con la palabra exacta: solo medida; apariencia dentro de la interfaz de Instagram: no probada; hora de publicacion del viernes (choca con el carrusel) y enlace del articulo aun sin publicar
- **Estructura:** gancho con objeto 3D > si/no > 5 senales numeradas (grafica, celular con candado, dona 58,26 %, parches, competencia) > si no se cumple, ajustar > guia gratis en 3D > cierre con foto sonriendo del autor
- **Receta:** Composicion HyperFrames 1080x1920 a 30 fps generada con script Python, todo anclado a frases de la voz (voz_palabras.json, inicio de escena = palabra - 0.30 s); fondo global con colores por escena y sin backdrop-filter; barridos lima+negro alternando horizontal/vertical; subtitulos en pastilla oscura a 1330 px (fuera de las zonas de interfaz de Instagram); render --workers 4; audio por remux con volume +1.5 dB y alimiter 0.84 (a -15.0 LUFS, pico -1.4); 3 renders en total
- **Medido:** 49.2 s; 1080x1920 30 fps; -15.0 LUFS, pico -1.4 dBFS; hyperframes check 0 errores; fotogramas casi inmoviles 10 %; render final 21.3 MB

**Lo bueno (repetir)**
- Misma voz reutilizada: cero creditos; boceto recortado a la pantalla en vez de la persona; solo 10 % de fotogramas casi inmoviles y ninguna pausa de 0.5 s o mas; capturas y hoja de 12 fotogramas reales antes de dar por bueno

**Lo malo (evitar)**
- Hizo falta un tercer render por solapes (sello girado contra el aviso de voz IA); pico de -0.9 dBFS corregido tras self_eval; el dato de movil 58,26 % no coincide con el 69,34 % del articulo

**Archivos:** `00_Ideas/cuando-redisenar-2026-11-02/reel-vertical-v2/salida/cuando-redisenar_reel-vertical_v2.mp4`

Etiquetas: vertical, reel, short, voz, motion-graphics, diseno-v2, 3d, vidrio

## V010 · Explainer horizontal: qué es un bot de trading (post 1014) · 2026-11-07

- **Pieza:** NOV-BLOG-01-H · horizontal 16:9 · 79.0 s · ruta `explainer de blog, motion graphics` · motor HyperFrames + ffmpeg · proyecto `caso-migracion-01`
- **Mensaje:** Explica qué es un bot, cinco etapas, cuatro capas de costo y siete controles; sin promesas, aviso de riesgo, CTA a la web
- **Aprobado por Guille:** «quedo brutal entonces ya lo puedo subir?»
- **Aprobado explícitamente:** 2026-11-07
- **Sin decidir (no usar como preferencia):** nada
- **Estructura:** gancho con escudo 3D; cinco etapas en nodos; cuatro tarjetas de costo; siete controles en lista con anillo; alerta de garantías; cierre con CTA y aviso legal
- **Receta:** voz eleven_v3 Nicolás Arrieta 0.65/0.92; subtítulos palabra por palabra; transiciones con fundido cruzado sin huecos; deriva continua de cada escena; +1.4 dB con alimiter level=disabled
- **Medido:** -15.5 LUFS, pico -0.9 dBFS, huecos hasta 4.2 por ciento

**Lo bueno (repetir)**
- transiciones sin huecos, 8 por ciento de fotogramas casi quietos, subtítulos desde el guion

**Lo malo (evitar)**
- la voz leyó el guion del dominio como la palabra guion: no escribir el dominio con guion en el texto hablado

Etiquetas: blog, explainer, trading

## V011 · Comparativa horizontal: bot A vs bot B (post 1018) · 2026-11-07

- **Pieza:** NOV-1018-H · horizontal 16:9 · 59.0 s · ruta `explainer de blog, fábrica de videos` · motor HyperFrames + ffmpeg · proyecto `caso-migracion-01`
- **Mensaje:** Compara dos bots por mercado y controles con cuatro preguntas; sin promesas; CTA a la web
- **Aprobado por Guille:** «Sí, aprobado»
- **Aprobado explícitamente:** 2026-11-07
- **Sin decidir (no usar como preferencia):** nada
- **Estructura:** balanza que se dibuja; dos nodos de mercado; cuatro tarjetas de preguntas; controles con anillos y check; alerta sin garantías; cierre
- **Receta:** video_fabrica.py desde video-spec.json con emblemas SVG que se dibujan; voz eleven_v3 Nicolás Arrieta; subtítulos corregidos con el guion
- **Medido:** -16.3 LUFS, pico -1.0 dBFS, huecos 0 por ciento

**Lo bueno (repetir)**
- elementos nuevos distintos al video anterior; cero créditos en gráficos; 107 de 1769 fotogramas casi quietos

**Lo malo (evitar)**
- volumen -16.3 LUFS, ligeramente bajo

Etiquetas: blog, comparativa, trading

## V012 · Video explicativo caso-video-blog-02 (horizontal + vertical) · 2026-11-24

- **Pieza:** Video explicativo de articulo de blog 16:9 y version vertical 9:16 · 1920x1080 y 1080x1920 · 56.0 s · ruta `hyperframes-voz-local` · motor hyperframes · proyecto `caso-video-blog-02`
- **Mensaje:** tres preguntas que revisar antes de usar un bot en una cuenta de fondeo
- **Aprobado por usuario:** «Voz aprobada / Aprobados»
- **Aprobado explícitamente:** voz sintetica local Kokoro em_alex (voz y MP4 aprobados); miniatura con titular corto e interruptor neon; version vertical con subtitulos palabra por palabra
- **Sin decidir (no usar como preferencia):** voz aun no comparada con la voz de marca de pago; sin musica nueva
- **Estructura:** gancho > tres preguntas clave > practicas > cierre con boton y aviso legal
- **Receta:** voz local Kokoro desde guion de 134 palabras; palabras con Whisper corregidas con el guion; hyperframes check; render; normalizar a -15.5 LUFS
- **Medido:** -15.5 LUFS horizontal; -15.7 LUFS vertical; pico -1.4 dBFS

**Lo bueno (repetir)**
- voz local sin gasto de creditos; QA de cortes, movimiento y fotogramas pasa

**Lo malo (evitar)**
- con 7 reglas la lista del vertical se solapaba con los subtitulos (arreglado solo en esa pieza, la plantilla no se toco); Whisper oyo mal 'Rendimientos' en la frase legal

Etiquetas: video, blog, voz-local, vertical, horizontal

## V013 · Reel tutorial calculadora caso-reel-03 (v2, 120 s) · 2026-11-30

- **Pieza:** Reel Instagram 9:16 tutorial de herramienta web · 1080x1920 · 120.1 s · ruta `screen-recording-protagonista + persona en alfa + voz en off` · motor hyperframes + rembg + ffmpeg · proyecto `caso-reel-03`
- **Mensaje:** Cómo usar la calculadora de costos de cierre del sitio, paso a paso
- **Aprobado por Guille:** «Aprobado»
- **Aprobado explícitamente:** estructura gancho con persona recortada en alfa (15 s) > tutorial de pantalla con voz en off y pasos rotulados > cierre con persona y tarjeta CTA; pantalla de la herramienta grande (~90 % del ancho) y subtitulos en el tercio inferior ignorando zonas de reserva (pedido v2); musica suave generada con IA por el usuario, 16 dB bajo la voz, mezcla -16 LUFS
- **Sin decidir (no usar como preferencia):** difuminar datos de la propiedad visibles en la grabacion; subtitulos bajo vs texto de la publicacion de Instagram
- **Estructura:** gancho persona alfa 0-15 s > portada del sitio 15-25 s > pasos 1-5 sobre pantalla 25-109 s > persona + logo + tarjeta CTA 109-120 s
- **Receta:** rembg (isnet/u2net_human_seg) solo en tramos de la persona (22,5 s de 198 s) -> ProRes 4444; captura 416 px escalada ~x2,4 en tarjeta con zooms; subtitulos por frase con palabras clave en dorado; anadir_musica.py (bed -16 dB, EQ -6 dB a 1,8 kHz)
- **Medido:** -16.0 LUFS; pico -2.7 dBFS; 1080x1920 30 fps BT.709

**Lo bueno (repetir)**
- v2 legible en telefono; gancho con pregunta del cliente; resaltes de pasos claros

**Lo malo (evitar)**
- v1: tarjeta de pantalla pequena dejaba ~40 % vacio (costo: una v2)
- ejecutor no marco pasos a tiempo y no vio la nota de musica (costo: mezcla manual del orquestador)

Etiquetas: reel, tutorial, screen-recording, alfa, voz, musica-ia

## V014 · Reel animado desde un carrusel de historias ya diseñado en Canva · 2026-12-11

- **Pieza:** reel de marca a partir de 5 páginas 1080x1920 aprobadas · 9:16 1080x1920, 30 fps, sin audio · 22.6 s · ruta `diseño aprobado en Canva reconstruido por capas y animado` · motor HyperFrames 0.8.162 + ffmpeg · proyecto `caso-grupo-agro-01`
- **Mensaje:** Contar el diseño estático en orden, sin textos ni imágenes nuevas
- **Aprobado por Guille:** «este fue el que quedo (versión con posiciones de Canva); quedo bien el video gracias»
- **Aprobado explícitamente:** (no se detalló: aprobación general de la pieza)
- **Sin decidir (no usar como preferencia):** Sin música ni voz; sin probar en un teléfono
- **Estructura:** 5 escenas (4.0, 5.6, 4.4, 4.8, 3.8 s) unidas por empuje vertical de 0.6 s; título visible desde el fotograma 0
- **Receta:** exportar cada página como verdad; rehacer fondos, velos y logos con los assets originales y la geometría de Canva; recortar textos y sellos de la exportación por diferencia; entradas por líneas y sellos con rebote; zoom lento en la foto
- **Medido:** 

**Lo bueno (repetir)**
- Eligió la variante con las posiciones exactas del diseño; texto y tipografía idénticos a Canva

**Lo malo (evitar)**
- La variante principal movía textos para esquivar la interfaz de Instagram y no fue la elegida

Etiquetas: canva, reel, capas, hyperframes, zona-segura

## V015 · Reel caso-reel-04 · motion con un objeto protagonista (estilo preferido) · 2026-12-26

- **Pieza:** Reel educativo 9:16 (v2) con voz y música · 1080x1920 · 37.7 s · ruta `motion-graphics` · motor hyperframes 0.8.162 + ffmpeg · proyecto `<carpeta-del-proyecto>/caso-reel-04`
- **Mensaje:** Antes de diseñar un sitio web, escribe en una frase quién llega y qué acción debe hacer; esa acción ordena todo lo demás
- **Aprobado por Guille:** «UUFFF ahora siii jajaja // Ve anotando en la skill de videos que asi quiero los videos»
- **Aprobado explícitamente:** el estilo de motion como preferencia para los próximos videos (references/estilo-motion-preferido.md); la muestra de 12 s, antes del video completo («ahora si queda como un prooooo completa los 37 segundos»); el video completo de 37,7 s
- **Sin decidir (no usar como preferencia):** gusto de los efectos y la música, y la bajada de música: no se pronunció por separado; zonas seguras y compresión de la red: sin probar en un teléfono
- **Estructura:** gancho con plantillas que pasan > campo en blanco > frase que se escribe > persona y acción se desprenden > botón y chat > la acción ordena la página > 5 preguntas > palabras del cliente > pregunta sin respuesta = página nueva > titulares > cierre que remite al blog
- **Receta:** Ventana 3D de vidrio siempre en cuadro (perspective 2100 px, rotateY -21 a +10 grados); cámara 1.00-1.075 con Hermite monótona; luces de fondo y formas de vidrio con paralaje, grano; titulares peso 300 + palabra clave 700 en color, palabra por palabra con máscara (0.5 s, escalonado 0.07 s); desenfoque SVG direccional solo en lo rápido; tiempos anclados a las palabras de la voz; efectos CC0; voz+sfx -14 LUFS y música -27.5 LUFS
- **Medido:** 37.700 s; 1080x1920 30 fps BT.709; -14.3 LUFS, pico -1.4 dBFS; voz sobre fondo 13.6 dB (mediana), 3.8 (p10); 0/1130 casi inmóviles

**Lo bueno (repetir)**
- Muestra de ~12 s aprobada antes de producir los 37 s: el resto salió sin rehacer el estilo
- Una sola ventana que continúa: 0 fotogramas casi inmóviles de 1130 (la versión anterior: 80 de 359 en sus primeros 12 s)
- Verificación sobre el MP4 final: verify_entrega, motion_energy, hyperframes check 0 errores, contraste 49/49 y transcripción 99/100 palabras

**Lo malo (evitar)**
- La versión anterior se rechazó por genérica: dibujo arriba y frase al centro en las 10 escenas, fondos planos y sin cámara (se rehízo entera)
- 240 fps + tmix para desenfoque dejó copias fantasma del texto: descartado
- Titular final visible sobre los primeros 11.5 s, texto de botón diminuto, una pregunta fuera de su tarjeta y música tapando la voz desde los 21 s: corregidos con re-renders de ~9 min

**Archivos:** `<carpeta-del-proyecto>/caso-reel-04/reel-v2_completo_1080x1920.mp4`; `<carpeta-del-proyecto>/caso-reel-04/portada-reel-v2.png`; `<carpeta-del-proyecto>/caso-reel-04/reel-v2_completo_es.srt`; `<carpeta-del-proyecto>/caso-reel-04/produccion-completo/`

Etiquetas: estilo-preferido, reel, vertical, voz, musica, sfx, motion-graphics, 3d, vidrio, hyperframes

## V016 · Los 12 principios de animación (pruebas en EffectCraft) · 2026-12-26

- **Pieza:** Pruebas didácticas, 12 seguidas, sin audio · 1080x1080 · 59.5 s · ruta `motion-graphics` · motor EffectCraft 0.27.0 (guion y render por consola) · proyecto `banco-pruebas-videos-diseno`
- **Mensaje:** Cada principio de animación, con y sin él, en 4 a 6 segundos
- **Aprobado por usuario:** «los 12 fundamentos quedaron geniales»
- **Aprobado explícitamente:** las 12 pruebas juntas, vistas en un solo video
- **Sin decidir (no usar como preferencia):** opinión sobre cada principio por separado; cuánto rebote usar en piezas de marca; EffectCraft frente a HyperFrames en una pieza real
- **Estructura:** una prueba por principio, cada una con su título, fondo de color propio y comparación sin/con
- **Receta:** 24 fps; formas simples con cara; mismo recorrido y mismos cuadros a los dos lados, cambia solo el principio; valores y claves en references/principios-animacion.md
- **Medido:** 1428 cuadros a 24 fps; revisado por fotogramas, sin verlo en tiempo real

**Lo bueno (repetir)**
- La comparación sin/con en el mismo cuadro deja ver el principio sin explicarlo
- Un guion por prueba y una librería común: cada una se rehace con una orden

**Lo malo (evitar)**
- El QA posterior halló 4 diferencias con los videos de origen: en arcos el segundo salto cae de cabeza; el aplauso lento va a 26 cuadros y no a 35; la carrera era una caminata; faltaba la cadena del brazo. Se corrigieron en una versión aparte y la aprobada no se tocó

Etiquetas: effectcraft, principios-animacion, personajes, didactico

## V017 · Video educativo vertical caso-reel-02 (pieza 1234, segunda versión) · 2026-12-27

- **Pieza:** Reel/Short 9:16 educativo de seguridad digital con voz, música y efectos · 1080x1920 · 51.6 s · ruta `motion-graphics` · motor hyperframes + voz Qwen + ffmpeg (voz, música, render y mezcla en el equipo remoto) · proyecto `<carpeta-del-proyecto>/caso-reel-02`
- **Mensaje:** Antes de usar criptomonedas, sabe quién controla tus claves: custodia, envío y acceso
- **Aprobado por Guille:** «Ufff brutal  cualquier música está bien puedes subirla»
- **Aprobado explícitamente:** el video nuevo completo, para subirlo (aprobación general: no señaló ningún elemento)
- **Sin decidir (no usar como preferencia):** voz: aceptó la del video (Qwen, descripción de hombre colombiano) sin comentarla; no escogió entre las 3 muestras; música: le da igual A (compuesta por código) o B (ACE-Step); no es preferencia por ninguna; volumen a -14 LUFS, duración, diseño de cada escena y objeto 3D: no se comentaron por separado
- **Estructura:** gancho en pregunta > billetera > plataforma > frase de recuperación > envío > acceso > engaño > riesgo > cierre con web
- **Receta:** Guion hablado. Barra de 3 capítulos (custodia, envío, acceso); título de dos pesos con la idea clave en el color de marca; una tarjeta-imagen por frase; un objeto 3D (llave) recorre todo el video; subtítulos palabra por palabra de 56 px con la palabra activa en color; cierre con logo, aclaración de no custodia, botón, web y aviso de riesgo; música bajo la voz y efectos CC0; etiqueta de voz sintética en los textos de publicación.
- **Medido:** 1080x1920, 30 fps, 51.6 s; -14.1 LUFS y -1.6 dBTP (música A), -14.0 y -1.6 (B); revisión de HyperFrames sin errores, contraste 73/73; sin tramos quietos de 0.8 s o más; sin huecos en los 8 cortes. No se vio en un teléfono antes de entregar.

**Lo bueno (repetir)**
- Lo que cambió frente al anterior (el usuario elogió el conjunto, no cada punto): subtítulos y aviso legal grandes y legibles
- Cada frase tiene su imagen y un mismo objeto 3D da continuidad
- Guion reescrito más hablado, con fuentes anotadas, y cierre con riesgo y web en pantalla
- Transcripción de control del audio ya mezclado contra el guion en las dos versiones de música

**Lo malo (evitar)**
- Versión anterior: subtítulos y aviso legal ilegibles en teléfono y palabras sin decir casi invisibles (costo: rehacer el video)
- Versión anterior: gráficos de trading en un tema de seguridad, lista sin sentido, tarjetas repetidas, tramos quietos y títulos montados en las transiciones
- Versión anterior: la voz deletreaba un dominio en voz alta
- Primer render remoto cancelado al codificar porque el proceso padre se cerraba (costo: repetir render; arreglado en remoto_equipo.py)
- Voz generada bien pero marcada como fallo por una alerta de Whisper sobre la marca (costo: traer archivos a mano; arreglado)

Etiquetas: reel, motion, voz, musica, educativo, vertical
