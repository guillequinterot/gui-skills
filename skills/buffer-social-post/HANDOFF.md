# HANDOFF — buffer-social-post

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`.

## 1. Qué es y cuándo se usa
Cliente seguro de la API GraphQL de Buffer para crear borradores, programar y publicar posts en redes, con mesura de cuota y sin exponer la clave. Se usa cuando el usuario pide un post en redes (LinkedIn, Instagram, YouTube…) o el post que acompaña a un artículo o un video.

## 2. Instalación y dependencias
- Viene con el repo gui-skills; en cada PC se enlaza con `tools/install.ps1` / `tools/install.sh` (junction en `~/.claude/skills/buffer-social-post`).
- Solo biblioteca estándar de Python 3. Cada persona necesita **su propia clave de Buffer** (Buffer > Settings > API) guardada fuera del repo y apuntada con `BUFFER_KEY_FILE`, `BUFFER_API_KEY` o `~/.buffer-social/config.json`.

## 3. Decisiones vigentes
| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-10-28 | Todo es borrador por defecto; publicar exige `--confirmo` y orden explícita del dueño | Guille (prueba «con mesura») | Publicar es una acción externa y visible |
| 2026-10-28 | Tope de 8 solicitudes por ejecución | Claude Code | Cuota compartida por cuenta (plan gratuito: 150/15 min, 600/24 h, hasta 3.000/30 días) |
| 2026-10-28 | Medios solo por URL pública https directa (la API no sube archivos) | Documentación de Buffer | Buffer descarga al publicar |
| 2026-12-26 | Sin fila en el registro de `contenido-sin-slop` no se crea borrador ni se programa | el mantenedor (pidió que todo contenido de redes pase por la puerta) | Es el último punto donde se puede frenar una pieza |

## 4. Registro de trabajos

> Una entrada por trabajo terminado o implementado y aprobado. Solo se agregan entradas al final; las correcciones van como entrada nueva. Se escribe con `tools/log_job.py`.

<!-- registro:inicio -->
### 2026-10-28 — creación de la skill (caso interno)
- **Hecho:** lectura de la documentación oficial (autenticación, primer post, programación, medios, límites de caracteres, errores, límites de la API); consultas de solo lectura con una clave real (organización, canales, esquema); creación y eliminación de borradores de texto en LinkedIn; cliente `buffer_api.py` con 16 pruebas sin red.
- **Salió bien:** el flujo borrador → listar → eliminar funciona de punta a punta; el esquema se confirmó por introspección (`CreatePostInput` exige `needsApproval`; la documentación no lo mostraba).
- **Salió mal / lecciones:** (1) la salida por redirección en Windows salía en cp1252: se fuerza UTF-8; (2) `read` de bash con un archivo sin salto final devuelve error y corta cadenas `&&`; (3) corrección: el tipo de metadatos de LinkedIn sí existía (`LinkedInPostMetadataInput`); mi script de introspección se rompió al imprimir un tipo de lista y lo interpreté mal. Lección: ante un fallo, leer el error antes de concluir que algo no existe.

### 2026-10-28 — primera publicación real con imagen (caso interno)
- **Pedido del dueño:** revisar la documentación (incluido el explorador), subir imágenes y videos a su hosting y hacer la prueba con imagen publicada de inmediato.
- **Hecho:** (1) el explorador web exige teclear la clave en un formulario: no se usó; se obtuvo el esquema por introspección (1 solicitud): `ImageAssetInput` (`url!`, `thumbnailUrl`, `metadata`), `VideoAssetInput`, `DocumentAssetInput` (`url!`, `thumbnailUrl!`, `title!`), metadatos de LinkedIn/Instagram/YouTube; (2) imagen de la tarjeta de un artículo publicado, convertida a JPG (LinkedIn no admite WebP de forma oficial) y subida por SCP al hosting con comprobación SHA-256 a `assets/social/<slug>/card.jpg`; (3) post de texto + imagen + enlace al artículo publicado con `ahora --confirmo`; (4) comprobado `sent`.
- **Salió bien:** URL pública directa aceptada por Buffer a la primera; 5 solicitudes en total.
### 2026-10-28 — carrusel de Instagram publicado (caso interno)
- **Pedido del dueño:** publicar en Instagram el carrusel de prueba de la línea gráfica. **Hecho:** se revisaron las 4 láminas (1080×1350) y sus afirmaciones contra el artículo (las 6 decisiones coinciden; el dato de 2,5 s coincide con web.dev); se convirtieron a JPG (calidad 90, 150–220 KB) y se subieron por SCP a `assets/social/<slug>/carrusel/` con SHA-256 verificado y respuesta 200 `image/jpeg`; se añadieron al script los metadatos de Instagram (`--ig-tipo`, `--primer-comentario`) con 3 pruebas nuevas; publicado con `ahora --confirmo` (4 imágenes) y comprobado `sent`.
- **Texto del post (Instagram):** la frase inicial del artículo, una invitación a deslizar para las 6 decisiones y el dato de Core Web Vitals, y la mención del sitio sin enlace (en Instagram no es clicable) con 4 hashtags. No se afirmó nada que no esté en el artículo (no se dijo «enlace en la bio» porque no consta).
### 2026-10-28 — regla de limpieza: «una vez publicado se procede a borrar del cPanel»
- **Pedido del dueño:** dejar escrito en la skill que, publicado el post, los medios se borran del cPanel (espacio limitado). **Hecho:** nuevo comando `buffer_api.py limpiar` (exige `--slug`, `--post`, `--org`, `--canal`; consulta el estado del post y **se niega si no es `sent`**; borra solo `assets/social/<slug>/` por SSH; comprueba 404), paso 7 del flujo y regla 4 en `SKILL.md`, 22 pruebas sin red (incluye slugs maliciosos) y prueba en vivo (rechazo con borrador y borrado con post `sent`). Configuración del hosting: `BUFFER_MEDIA_*`, `~/.buffer-social/config.json` o `canva_tmp_*` del dueño.
- **Lección:** las pruebas «sin red» llamaban a una URL real (HEAD); al borrarse las imágenes fallaron. Ahora una variable de entorno (`BUFFER_TEST_SIN_RED`) desactiva esa comprobación solo en simulación.
- **Convención de alojamiento (propuesta):** `assets/social/<slug-del-articulo>/<pieza>.jpg|png|pdf|mp4` en el hosting del dueño; archivos con nombre estable, sin redirecciones ni firmas.
- **Regla candidata (1 caso, no es regla aún):** pedir siempre introspección del tipo antes de usar un campo que la documentación no muestra.

### 2026-10-28 · banco-pruebas-buffer-api · guille

- **Qué se hizo:** Skill nueva buffer-social-post: cliente seguro de la API GraphQL de Buffer (borrador por defecto, --confirmo para publicar, tope de 8 solicitudes, clave nunca impresa), documentacion leida y verificada en vivo: canales, borrador, post con imagen en LinkedIn, carrusel de 4 imagenes en Instagram, eliminar y limpiar medios del hosting tras 'sent'. 22 pruebas sin red.
- **Salió bien:** El flujo borrador -> publicar -> comprobar -> limpiar funciona de punta a punta; la introspeccion del esquema encontro campos que la documentacion no mostraba (needsApproval, metadatos obligatorios de Instagram).
- **Salió mal / incidencia:** Una prueba 'sin red' dependia de una URL real y fallo al borrarse la imagen; la salida redirigida en Windows salia en cp1252; un fallo de introspeccion se interpreto mal al principio.
- **Regla candidata:** Los medios alojados para publicar en redes se borran del hosting tras 'sent' (con comando que se niega antes de ese estado).
- **Herramientas:** Python 3 estandar; API GraphQL de Buffer; SSH al hosting del usuario

### 2026-10-29 · banco-pruebas-buffer-youtube-shorts · guille

- **Qué se hizo:** Se añadió el soporte de YouTube al cliente (título, privacidad, categoría, contenido sintético) y se documentó con una prueba real que Buffer solo publica Shorts de YouTube (vertical o 1:1, hasta 3 minutos) y no acepta miniatura propia en videos. Se programaron después posts con video en LinkedIn, Instagram (reel) y YouTube (Short).
- **Salió bien:** 28 pruebas sin red; el error de miniatura de video es claro; el rechazo de un video horizontal de 3:10 quedó documentado con el mensaje real de la API; la programación con confirmación explícita funcionó y se verificó con listar.
- **Salió mal / incidencia:** El primer intento de publicar un video horizontal largo en YouTube por Buffer falló; hubo que subirlo a mano. El resultado real de video en LinkedIn, reel de Instagram y Short de YouTube se confirma cuando Buffer los envíe. Incidencia: Buffer no admite video largo ni miniatura propia en YouTube; el script lo avisa y rechaza la combinación.
- **Regla candidata:** ninguna
- **Herramientas:** buffer_api.py, test_buffer_api.py

### 2026-11-08 · caso-migracion-01 · guille

- **Qué se hizo:** El cliente ahora soporta Facebook (metadata type reel, exigido para video), TikTok, la marca de IA (--ia) y el comando limites; 9 pruebas nuevas; HANDSHAKE 0.2.0. Se publicó un video vertical de unos 40 s en YouTube Short, TikTok, Instagram reel y Facebook reel.
- **Salió bien:** Los cuatro canales llegaron a sent en menos de un minuto; el MP4 temporal alojado en la biblioteca de medios del CMS se borró tras sent con 404 comprobado; limites leyó el plan real (5.000 posts programados, no 10).
- **Salió mal / incidencia:** La publicación de texto o imagen en Facebook con este cliente sigue sin probar (solo se verificó video); durante el trabajo se usó primero un envoltorio propio del proyecto y después se llevaron los metadatos al cliente. Incidencia: Se asumía un tope de 10 posts programados (plan gratuito); la cuenta de pago tenía 5.000.
- **Regla candidata:** ninguna
- **Herramientas:** buffer_api.py, test_buffer_api.py

### 2026-11-22 · caso-redes-02 · guille

- **Qué se hizo:** Se programaron 5 posts de un paquete semanal con varios ejecutores: documento PDF y carrusel de 10 imagenes (LinkedIn e Instagram, lunes 18:00), video horizontal (LinkedIn, miercoles 08:00) y reel mas Short con el mismo MP4 vertical (Instagram y YouTube, viernes 12:00). Antes se reintentaron dos posts de video que habian fallado (nuevo post por canal con ahora --confirmo) y se borraron los dos fallidos. Medios en carpetas temporales del hosting, una para el carrusel y otra para los videos, para limpiarlas por separado cuando todo figure sent.
- **Salió bien:** El orquestador verifico de forma independiente con listar (estado, hora UTC, un solo post por canal) y con el SHA-256 y el tipo de cada URL publica. Texto exacto tomado por programa de los bloques aprobados. Un solo intento por post. Carpeta de medios separada por tipo evita borrar videos al limpiar el carrusel.
- **Salió mal / incidencia:** listar no devuelve los medios adjuntos ni el mensaje de error de un post fallido; hay que comprobarlos en la respuesta de creacion o en la interfaz. La API no ofrece reintentar un post fallido, solo crear otro. Un ejecutor en modo -p no tenia la clave: hace falta pasar BUFFER_KEY_FILE en el entorno. Incidencia: Cuota del mes baja tras muchas lecturas de diagnostico; un ejecutor ahorro llamadas con un solo listar por canal. Una comparacion de hash fallo por cortar la descarga por tiempo del propio script de prueba; repetida con tiempo suficiente coincidio.
- **Regla candidata:** Programar varios posts de video con ejecutores distintos: usar una carpeta de medios por tipo de pieza y limpiar solo cuando todos sus posts figuren sent.
- **Herramientas:** buffer_api.py, hosting por scp con SHA-256

### 2026-12-24 · caso-migracion-01 · guille

- **Qué se hizo:** Cargas por tandas con script propio en tres cuentas: videos, carruseles (PDF y varias imagenes) e imagenes en LinkedIn, Facebook, Instagram, TikTok, YouTube y Google Business, mas tareas programadas para lo que no cabe en la cola.
- **Salió bien:** Cargadores idempotentes: simulan por defecto, miran la cola antes de crear, omiten lo ya programado y verifican cada post contra la API con hash del medio.
- **Salió mal / incidencia:** Un cargador no veia la cola y habria duplicado publicaciones; se detecto en revision antes de la primera carga real. Incidencia: En una cuenta, la consulta posts con filtro de estado que incluye needs_approval junto a scheduled devolvio lista vacia SIN error (en otra cuenta el mismo filtro si respondio). Solucion: pedir sin filtro de estado, filtrar en el script y detenerse si no aparece ningun enviado. Ademas la API marca obsoleto el campo url de los medios (pide id) con retiro anunciado para el 14-abr-2027.
- **Regla candidata:** Antes de crear en lote, comprobar que la lectura de la cola devuelve algo conocido; una cola vacia sin error se trata como lectura fallida.
- **Herramientas:** no indicadas

### 2026-12-24 · caso-video-blog-01 · guille

- **Qué se hizo:** Se cambio la portada de un reel ya programado en Instagram y se programaron un carrusel y un documento PDF con un cargador en seco primero.
- **Salió bien:** editPost sobre el mismo post permitio fijar la portada sin borrar ni recrear; comparacion antes y despues de toda la cola confirmo que solo cambiaron la portada, su miniatura y updatedAt.
- **Salió mal / incidencia:** La pieza programada afirmaba un conteo de articulos que ya habia quedado viejo el mismo dia. Incidencia: Para cambiar solo la portada hay que reenviar el mismo video en el asset con metadata.thumbnailOffset (ms) y los metadatos de Instagram; texto, hora y modo se omiten para que se conserven.
- **Regla candidata:** Antes de programar, revisar que las cifras de la pieza sigan siendo ciertas en la fecha de salida.
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-redes-sociales · guille

- **Qué se hizo:** exige la puerta antes de borrador o programación
- **Salió bien:** Buscar primero las coincidencias entre skills y pedir una segunda revisión a otra IA encontró conexiones anotadas que no existían
- **Salió mal / incidencia:** Sin probar en un caso real; la puerta de la primera versión dejaba cambiar medios después de aprobar el texto
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-27 · caso-redes-02 · guille

- **Qué se hizo:** Cambiar texto y adjuntos (PDF de 10 paginas y 10 imagenes) de dos posts ya programados, con respaldo previo.
- **Salió bien:** editPost cambia texto y adjuntos conservando ID, fecha y hora: no hay que borrar ni se ocupa cupo del plan.
- **Salió mal / incidencia:** nada relevante
- **Regla candidata:** Para corregir un post programado, respaldar y editar (editPost) en vez de borrar y crear.
- **Herramientas:** API GraphQL de Buffer

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
| Ante un campo que la documentación no muestra, usar introspección del tipo antes de enviarlo | banco-pruebas-buffer-api | candidata |
| Los medios alojados para publicar en redes se borran del hosting tras 'sent' (con comando que se niega antes de ese estado). | banco-pruebas-buffer-api | candidata |
| Programar varios posts de video con ejecutores distintos: usar una carpeta de medios por tipo de pieza y limpiar solo cuando todos sus posts figuren sent. | caso-redes-02 | candidata |
| Antes de crear en lote, comprobar que la lectura de la cola devuelve algo conocido; una cola vacia sin error se trata como lectura fallida. | caso-migracion-01 | candidata |
| Antes de programar, revisar que las cifras de la pieza sigan siendo ciertas en la fecha de salida. | caso-video-blog-01 | candidata |
| Para corregir un post programado, respaldar y editar (editPost) en vez de borrar y crear. | caso-redes-02 | candidata |
