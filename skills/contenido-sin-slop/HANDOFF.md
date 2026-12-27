# HANDOFF — contenido-sin-slop

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`.

## 1. Qué es y cuándo se usa

Puerta de calidad contra el **slop** (contenido de baja calidad hecho con IA, en cantidad y sin revisión). Se usa antes de
publicar o entregar texto, imágenes, video, carruseles o PDFs hechos o asistidos con IA, y en cualquier flujo de
publicación automática. Es transversal: la llaman `seo-content-system`, `direct-visual-design`, `canva-design`,
`video-editing-ai-agent` y `video-aprender`.

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh`); no se copia a mano.
- Dependencias externas: ninguna (el detector usa solo la biblioteca estándar de Python 3).

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-10-26 | La skill evalúa **valor para el lector y procedencia**, no apariencia; los patrones de lenguaje son síntomas y el detector es solo ayuda | el mantenedor (pidió la skill tras investigar el tema) | Las políticas de Google y YouTube hablan de propósito y valor, no de método; la guía de Wikipedia advierte que los síntomas no prueban nada y que corregir solo la superficie oculta el problema |
| 2026-10-26 | Nada de «humanizadores», errores a propósito, cuotas de palabras ni porcentajes de detectores | el mantenedor | Es slop de otro tipo y empeora el texto; coincide con la regla de `seo-content-system` contra la ingeniería lingüística forzada |

| 2026-10-26 | Se añade un **semáforo por párrafo** (modo revisión) con cinco preguntas y reglas por tipo de párrafo; el detector da la luz provisional y quien revisa fija la final | el mantenedor (lo pidió, aportó las fuentes) | Las ocho fuentes coinciden en que el slop es falta de novedad, especificidad, respaldo y voz propia, no una apariencia; un criterio por párrafo permite decir qué falta en cada uno |
| 2026-10-26 | Se rechaza el consejo de reescribir un blog ajeno con IA «para que se parezca menos al original» (video de YouTube, fuente 6): se marca rojo (spinning) | el mantenedor (pidió analizar las fuentes; decisión tomada al diseñar la rúbrica, pendiente de su visto bueno final) | Es contenido ajeno disimulado, sin nada propio |
| 2026-12-26 | Todo contenido de redes pasa por esta puerta y deja una fila con la huella del archivo revisado (`references/04-integracion.md`, sección 5) | el mantenedor (pidió que todo pase por aquí); el formato del registro es propuesta | Sin evidencia, «ya lo revisé» no se puede comprobar |

## 4. Registro de trabajos

> Una entrada por trabajo terminado o implementado y aprobado. Solo se agregan entradas al final; las
> correcciones van como entrada nueva. Casos solo con código `caso-<tipo>-<NN>`. Formato:
> `templates/entrada-de-trabajo.md`. Se escribe con `tools/log_job.py`.

<!-- registro:inicio -->

### 2026-10-26 · banco-pruebas-semaforo-parrafo · guille

- **Qué se hizo:** Se añadió un semáforo por párrafo (rojo/amarillo/verde) con cinco preguntas (novedad, especificidad, respaldo, lo propio, función) sacadas de ocho fuentes (siete páginas y un video); rúbrica en references/06, opción --semaforo en slop_lint.py y 12 pruebas nuevas
- **Salió bien:** El detector dio luz provisional útil en dos artículos reales en español; corregidos mención vs uso (frases entre comillas), menús y pies de página en HTML; 38 pruebas en verde
- **Salió mal / incidencia:** Las fuentes son blogs y glosarios casi todos de vendors: los umbrales numéricos son iniciales; quedan falsos amarillos (definiciones largas sin cifras) y falsos verdes (párrafo vacío sin síntomas) Incidencia: El punto 9 de la lista de fuentes llegó vacío; el video recomienda reescribir blogs ajenos con IA (spinning), se rechazó y se marca rojo
- **Regla candidata:** Frases entre comillas no cuentan como síntomas (mención vs uso); umbral de 60 palabras sin anclajes = amarillo
- **Herramientas:** slop_lint.py --semaforo, WebFetch, yt-dlp (subtítulos)

### 2026-10-30 · banco-pruebas-seo-skills-terceros · guille

- **Qué se hizo:** Anadida la referencia 07: puntaje 1 a 100 por bloque, excepciones SEO, dieciseis familias de senales, cinco dimensiones y salida JSON, desde la skill no-slop de seo-skills.com
- **Salió bien:** Complementa el semaforo sin sustituirlo; resuelve que repetir la keyword en titulos, FAQ e introduccion no es relleno; las 38 pruebas existentes siguen en verde
- **Salió mal / incidencia:** La equivalencia puntaje-semaforo y los puntos de corte son propuestas sin probar; slop_lint.py no detecta aun las familias nuevas
- **Regla candidata:** Repetir la keyword en titulos, encabezados, introduccion y FAQ no es slop; el relleno de keywords dentro de una oracion si
- **Herramientas:** no indicadas

### 2026-11-06 · caso-migracion-01 · guille

- **Qué se hizo:** Revisión del contenido publicado de un sitio YMYL de trading: detector con semáforo sobre las 35 entradas y lectura humana de una muestra con las cinco preguntas, cruzada con repeticiones literales de párrafos entre artículos y con las fuentes externas enlazadas.
- **Salió bien:** El cruce entre piezas encontró lo que el detector no ve: 8 artículos con el mismo aviso final y 8 con la misma referencia, y una fuente oficial enlazada en 25 sitios que ya daba 404.
- **Salió mal / incidencia:** El detector dio 34 de 35 documentos en verde (0 párrafos rojos) para una serie de artículos que falla en novedad y en lo propio: sus ejemplos son ficticios y no nombran a la marca. Un semáforo en verde no equivale a pasar la puerta. Incidencia: nada relevante
- **Regla candidata:** El detector solo ve síntomas dentro de un texto: añadir al informe un chequeo de párrafos repetidos entre piezas, de menciones de la marca y de enlaces externos rotos antes de dar un verde.
- **Herramientas:** slop_lint.py --semaforo, Python (comparación de fragmentos de 8 palabras)

### 2026-11-06 · caso-migracion-01 · guille

- **Qué se hizo:** Semaforo formal (detector --semaforo + revision manual de las 5 preguntas y de los hechos contra el resumen del estudio) a un parrafo nuevo de 165 palabras antes de publicarlo en un pilar de contenido YMYL de trading automatizado. Resultado verde; se publico.
- **Salió bien:** El detector dio verde provisional y la revision manual coincidio; verificar la fuente en Crossref y Europe PMC (la pagina del editor bloquea robots) permitio comprobar cada afirmacion contra el resumen, sin describir el estudio de memoria. Se anoto que lo propio es el criterio y no un caso real, con la via para mejorarlo.
- **Salió mal / incidencia:** El detector solo ve pistas: no evalua novedad ni verdad, y la unica pista fue una nota de legibilidad por mas de 120 palabras. Un parrafo suelto dentro de un articulo largo no encaja del todo con la puerta pensada para piezas completas.
- **Regla candidata:** Si la pagina de la fuente bloquea robots, verificar titulo, autores, ano y resumen en registros publicos (Crossref, Europe PMC) antes de atribuir contenido a un estudio.
- **Herramientas:** no indicadas

### 2026-11-07 · caso-migracion-01 · guille

- **Qué se hizo:** Semaforo formal (detector --semaforo + revision manual) a tres piezas antes de publicar en un sitio YMYL de trading automatizado: una entrada enriquecida con material propio y dos pilares nuevos que fusionan cinco articulos genericos. Resultado verde en las tres; se publicaron.
- **Salió bien:** Las fuentes se verificaron una por una contra el texto (documentacion del fabricante, marcos NIST y OWASP, una regla federal y un articulo academico) y cinco frases que iban mas alla de la fuente se corrigieron antes de publicar. Se uso solo material propio verificable, se descarto una cifra de rentabilidad de un informe interno y no se citaron cifras de rentabilidad de cuentas publicas.
- **Salió mal / incidencia:** El detector marco amarillos en parrafos largos sin cifra aunque eran marco atribuido o datos propios: sirve de pista, no de juez. Una de las piezas quedo con reserva de sustancia por no haber un caso real de registro. Las respuestas del dueno llegaron incompletas y el texto tuvo que dejar preguntas abiertas en vez de respuestas.
- **Regla candidata:** En piezas que describen un proceso de la propia marca, escribir solo lo que el dueno confirmo por escrito y dejar como pregunta para el lector lo que falte; no rellenar con suposiciones plausibles.
- **Herramientas:** no indicadas

### 2026-11-08 · caso-migracion-01 · guille

- **Qué se hizo:** Se documentó que los enlaces propios con utm_* puestos a propósito para medir una campaña son un falso positivo del detector y se corren con --ignorar utm; los utm de fuentes citadas siguen siendo un resto objetivo.
- **Salió bien:** Con --ignorar utm el texto de red social pasa sin hallazgos y la limpieza de utm en terceros se conserva.
- **Salió mal / incidencia:** nada relevante
- **Regla candidata:** ninguna
- **Herramientas:** slop_lint.py --ignorar utm

### 2026-11-22 · caso-redes-02 · guille

- **Qué se hizo:** Puerta anti-slop pasada sobre un articulo, una guia PDF, los textos de seis posts y los guiones de dos videos de un mismo paquete semanal; se rehizo el texto de los videos a un registro limpio y se retiro un ejemplo que el articulo presentaba como uso permitido sin que los terminos lo respaldaran.
- **Salió bien:** El semaforo por parrafo sirvio como compuerta repetible por cada ejecutor; lo no verificable (como cuanto tarda un proceso) se dejo con cautela y se pidio confirmar al usuario. El texto final de los videos se cerro en un solo archivo antes de grabar.
- **Salió mal / incidencia:** El detector marco en rojo corchetes de plantilla en un prompt (falso positivo); los amarillos quedaron para lectura humana.
- **Regla candidata:** ninguna
- **Herramientas:** slop_lint.py, semaforo por parrafo

### 2026-12-26 · banco-pruebas-redes-sociales · guille

- **Qué se hizo:** puerta obligatoria para toda pieza de redes, con registro y huella de texto, medios y subtítulos
- **Salió bien:** Buscar primero las coincidencias entre skills y pedir una segunda revisión a otra IA encontró conexiones anotadas que no existían
- **Salió mal / incidencia:** Sin probar en un caso real; la puerta de la primera versión dejaba cambiar medios después de aprobar el texto
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-redes-sociales · guille

- **Qué se hizo:** 1.3.1: en el registro por pieza, un juego de archivos por pieza, decisión pendiente cuando falta un dato del dueño y columna semaforo ligada a la decisión; una prueba nueva del cotejo
- **Salió bien:** El cotejo ya bloqueaba cualquier decisión distinta de publicar: no hubo que cambiar el código
- **Salió mal / incidencia:** Sin usar en una tanda real; el detector sigue sin ver novedad ni verdad
- **Regla candidata:** ninguna
- **Herramientas:** puerta_huella.py y sus pruebas

### 2026-12-27 · caso-reel-02 · guille

- **Qué se hizo:** Puerta de contenido del video antes de entregar: guion con fuentes abiertas, aviso de riesgo, voz sintética declarada en los textos
- **Salió bien:** Quedó registro de la puerta en verde y el usuario aprobó la pieza
- **Salió mal / incidencia:** Al entregar, la revisión humana seguía marcada como pendiente en el registro del proyecto; falta anotar allí la aprobación
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
| Los síntomas de lenguaje en español de `references/02-…` (marcados «candidato») solo pasan a «fuente» cuando haya una fuente verificable o se repitan en varios casos | — | candidata |
| Frases entre comillas no cuentan como síntomas (mención vs uso); umbral de 60 palabras sin anclajes = amarillo | banco-pruebas-semaforo-parrafo | candidata |
| Repetir la keyword en titulos, encabezados, introduccion y FAQ no es slop; el relleno de keywords dentro de una oracion si | banco-pruebas-seo-skills-terceros | candidata |
| El detector solo ve síntomas dentro de un texto: añadir al informe un chequeo de párrafos repetidos entre piezas, de menciones de la marca y de enlaces externos rotos antes de dar un verde. | caso-migracion-01 | candidata |
| Si la pagina de la fuente bloquea robots, verificar titulo, autores, ano y resumen en registros publicos (Crossref, Europe PMC) antes de atribuir contenido a un estudio. | caso-migracion-01 | candidata |
| En piezas que describen un proceso de la propia marca, escribir solo lo que el dueno confirmo por escrito y dejar como pregunta para el lector lo que falte; no rellenar con suposiciones plausibles. | caso-migracion-01 | candidata |
