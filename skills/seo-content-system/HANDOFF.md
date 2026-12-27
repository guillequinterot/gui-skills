# HANDOFF — seo-content-system

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`.

## 1. Qué es y cuándo se usa

Sistema editorial y de medición para SEO, AEO y GEO: investigación de demanda, estrategia y arquitectura,
briefs, redacción, on-page, técnico, local, programático, búsqueda social, entidad, medición y
actualización. Se usa **antes** de escribir, planificar, auditar u optimizar cualquier contenido.

Relación con otras skills del repo:

- **`web-go-high-level-ia`** es su sub-skill para el SEO que se implementa dentro del constructor de IA de
  GoHighLevel (esta skill decide qué se escribe y se indexa; aquella, cómo se construye y se transfiere).
- **`rea-reverse-engineer`** es skill de apoyo: entiende cómo está construida una página de referencia o de un
  competidor (HTML crudo frente a renderizado, schema, outline). Se llama por porción.
- **`social-content-system`** es su hermana para redes: sirven por separado o unidas (artículo → redes → artículo).
  Esta skill decide intención, keywords y páginas; aquella, ganchos, comunidad y calendario.
- **`direct-visual-design`** fija la dirección visual; esta skill, lo que se escribe y se indexa en cada página.
- **`seo-content-system-web-hosted`** es una **versión generada** de esta skill para Claude.ai / ChatGPT sin
  sistema de archivos (`tools/build_hosted.py`); nunca se edita a mano.
- `screaming-frog-seo` (skill externa, opcional, **no incluida en gui-skills**): si la tienes con su MCP, es la
  fuente de datos reales de crawl para los modos `technical`/`audit`; si no, se pide una exportación CSV/XLSX.

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh`); no se copia a mano. `scripts/install.py`
  es solo un ayudante para Codex / Antigravity / instalaciones por proyecto (enlaces desde el repo).
- Python 3.9 o superior, solo biblioteca estándar. Sin red, `research_update.py` informa el error de cada
  fuente y sigue.
- **Obsidian es opcional.** Si se usa: clave `obsidian_vault` (y opcionalmente `obsidian_seo_folder`,
  `obsidian_projects_folder`, `obsidian_registry_note`) en `~/.gui-skills/config.json`, o la clave heredada
  `vault` de `~/.seo-content-system.json`, o la variable `SEO_OBSIDIAN_VAULT`. Para que el agente lea y escriba
  la bóveda hace falta además el MCP de Obsidian (ver `references/platform-installation-and-sync.md`).
- Sin bóveda, la memoria vive en `memoria/` dentro de la skill y el estado del recopilador en
  `~/.gui-skills/seo-research-state.json`.
- Datos reales (Search Console, GA4, Clarity) solo si el usuario los conecta; la skill nunca finge acceso.

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-07-23 | Separar la recopilación automática de novedades de la promoción de reglas: el script recopila, el agente verifica y solo se promueve tras repetición, contraste o validación | guille | Evitar convertir una observación o una noticia en regla; protocolo de actualización |
| 2026-07-23 | Mantener intención de búsqueda y etapa del journey como campos independientes en briefs y estrategia | guille | La intención describe la búsqueda actual; el journey, la relación con la decisión o la marca |
| 2026-07-23 | La skill es la primera capa obligatoria para todo trabajo de contenido (SEO, AEO, GEO, briefs, metadata, arquitectura, medición, actualización) | guille | Instrucción del mantenedor al montar el sistema |
| 2026-08-25 | Paso 0 obligatorio «memoria primero»: leer antes de producir cualquier salida; si no es accesible, decirlo y marcar la salida como no contrastada; nunca simular la consulta (hasta 2026-10-16 la memoria era solo la bóveda de Obsidian; hoy es HANDOFF/HANDSHAKE + `memoria/` y, opcional, la bóveda) | guille | Evitar que el modelo trabaje de memoria entrenada cuando existe contexto más actual |
| 2026-08-25 | Prohibida la ingeniería lingüística forzada dentro del texto (densidades objetivo, sinónimos inyectados, anáforas obligatorias, conectores por cuota) | guille | Experimento de 90 días de la agencia del mantenedor: lenguaje natural 118 citaciones frente a 9 del optimizado (evidencia direccional, n=2 sitios, un sector, un idioma, datos de Copilot) |
| 2026-08-25 | Preferir páginas agrupadoras por tipología frente a microURLs por keyword aislada | guille | El agrupador concentró más del 50 % de las citaciones del experimento y un caso de escala mostró magnitud parecida (dominio con autoridad previa, no replicable de inmediato) |
| 2026-08-25 | Incorporar entidad/Wikidata (con advertencia de notabilidad y sin ediciones promocionales), comunidades LATAM con identidad declarada y YouTube como superficies; añadir los modos `geo` y `entity` y distinguir entrenamiento de recuperación | guille | Cambios 3 a 7 de la actualización GEO; no asumir que Reddit/Quora son el canal principal en LATAM sin verificar |
| 2026-08-25 | Las cifras de terceros sobre Reddit, Wikipedia o YouTube se citan siempre con fuente, fecha y condición de estudio externo | guille | Son correlacionales y volátiles |
| 2026-08-25 | Sin campo `tags` en el frontmatter de `SKILL.md` | guille | El validador de skills solo admite `name`, `description`, `license`, `metadata` y `allowed-tools` |
| 2026-08-26 | Versión web hosted = 10 documentos temáticos + instrucciones de proyecto + memoria sin Obsidian, **generada por script** y regenerada ante cambios significativos; `keyword-research-ia-local-desktop.md` queda fuera por ser específico de entorno con acceso local | guille | Límites prácticos de archivos de conocimiento en Claude Projects y Custom GPT; mantener dos versiones a mano las desincroniza |
| 2026-08-26 | Puente de datos en el entorno hosted: procesos locales exportan Search Console/GA4/Bing a Google Sheets y el Project/GPT lee el Sheet por el conector de Drive | guille | Ni Claude.ai ni ChatGPT tienen conector nativo de esas fuentes |
| 2026-10-13 | `web-go-high-level-ia` es sub-skill de esta skill para el SEO dentro del constructor de IA de GoHighLevel | guille | Separar qué se escribe/indexa de cómo se construye y transfiere |
| 2026-10-15 | `rea-reverse-engineer` es skill de apoyo (llamada por porción, nivel N1 por defecto) para entender competidores y referencias; una correlación con una página no se convierte en regla | guille | Ver cómo está construido un competidor sin copiarlo |
| 2026-10-16 | El repo gui-skills es la fuente canónica; Obsidian pasa a ser opcional (Paso 0 lee HANDOFF/HANDSHAKE y `memoria/`; los scripts caen a `memoria/` si no hay bóveda); `install.py` ya no refresca desde la bóveda; `screaming-frog-seo` pasa a ser skill opcional no incluida | guille | Compartir la skill con personas que no usan Obsidian y eliminar copias desfasadas |
| 2026-12-26 | Tres modos con `social-content-system` (solo SEO, solo redes, unidas); los ganchos y las llamadas a la acción de redes salen de esta skill, que conserva el paquete que entrega y lo que vuelve | el mantenedor (pidió que sirvan por separado y unidas) | Evitar dos métodos distintos para lo mismo |

## 4. Registro de trabajos

> Una entrada por trabajo terminado o implementado y aprobado. Solo se agregan entradas al final; las
> correcciones van como entrada nueva. Casos solo con código `caso-<tipo>-<NN>`. Formato:
> `templates/entrada-de-trabajo.md`. Se escribe con `tools/log_job.py`.

<!-- registro:inicio -->

### 2026-07-23 · caso-mantenimiento-01 · guille

- **Qué se hizo:** Creación del sistema: skill v1.0/1.1 con modos de trabajo, 28 referencias, plantillas, scripts de aprendizaje y de investigación periódica, y la memoria viva en una bóveda de Obsidian (inicio, conocimiento, investigación, estrategia, producción, medición, aprendizaje, plantillas, fuentes, proyectos). Primer «Estado SEO» de la investigación periódica y primeras dos decisiones (recopilar vs. promover; intención y journey separados).
- **Salió bien:** Separar lo estable (procedimiento y referencias en la skill) de lo extenso (memoria fuera de la skill); la regla «el recopilador no convierte novedades en verdad».
- **Salió mal / incidencia:** Nada relevante en este alta; la dependencia total de la bóveda se resolvió después (2026-10-16).
- **Regla candidata:** ninguna
- **Herramientas:** Python 3 (biblioteca estándar), MCP de Obsidian, scheduler del sistema

### 2026-08-12 · caso-web-biotech-01 · guille

- **Qué se hizo:** El mantenedor aportó un documento marco de SEO técnico, indexación y resultados enriquecidos (URLs, hreflang, home, fichas de producto, rendimiento, schema, checklist de auditoría) y se incorporó verbatim como `references/technical-seo-lineamientos-generales.md`; su primera aplicación real fue este proyecto web.
- **Salió bien:** Conservar el documento tal cual como fuente de reglas técnicas y cruzarlo con las referencias editoriales que cubren el mismo terreno con más contexto.
- **Salió mal / incidencia:** Nada relevante.
- **Regla candidata:** ninguna
- **Herramientas:** Markdown; auditoría contra la checklist del propio documento

### 2026-08-25 · caso-mantenimiento-02 · guille

- **Qué se hizo:** Actualización GEO con siete cambios a partir del experimento de 90 días de la agencia del mantenedor (artículo público del 2026-08-24 y resumen de 15 láminas): regla «memoria primero», prohibición de la ingeniería lingüística forzada, comunidades (Reddit/Quora, LATAM), diversificación de canales y YouTube, tripletas semánticas, Wikidata y grafo de conocimiento, y agrupadores; se añadieron los modos `geo` y `entity` y las referencias `ai-citation-and-geo-playbook`, `entity-presence-and-knowledge-graph`, `channel-diversification-and-youtube-seo`, `community-search-reddit-quora` y `editorial-pattern-long-form`. Se generó además el adaptador para asistentes web (`WEB-ASSISTANT-PROMPT.md`) y el manifiesto 1.1.0.
- **Salió bien:** Editar la fuente canónica y dividir en referencias temáticas con ciclos de revisión distintos; validar la skill con el validador de skills en UTF-8.
- **Salió mal / incidencia:** (1) La copia instalada tenía la línea sobre `screaming-frog-seo` que no existía en la fuente canónica: se portó antes de refrescar para no perderla. (2) El validador de skills rechazó `tags` en el frontmatter: se retiró. (3) La copia operativa de Codex estaba retrasada respecto a la fuente: se actualizó.
- **Regla candidata:** Antes de refrescar una copia instalada, comparar contra la fuente canónica y portar lo que solo exista en la copia (hoy no aplica: la instalación es por enlaces).
- **Herramientas:** Obsidian, `quick_validate.py` de skills, instalador por copia (retirado)

### 2026-08-26 · caso-mantenimiento-03 · guille

- **Qué se hizo:** Versión web hosted: 10 documentos temáticos de conocimiento (consolidando las referencias), instrucciones de proyecto adaptadas de `SKILL.md`, archivo de memoria sin Obsidian y guía de instalación para Claude.ai (Project) y ChatGPT (Custom GPT/Project). Se definió el puente de Search Console/GA4/Bing por Google Sheets.
- **Salió bien:** Consolidar por tema (en vez de subir ~34 archivos sueltos) y generar la carpeta con un script en lugar de editarla a mano.
- **Salió mal / incidencia:** La instantánea quedó desfasada de la fuente (le faltaba la línea de `screaming-frog-seo` en `topical-map-and-content-architecture`) porque no existía un generador versionado; desde 2026-10-16 se regenera con `tools/build_hosted.py`.
- **Regla candidata:** Todo artefacto derivado se genera con script y lleva un `--check` que detecta si está desfasado.
- **Herramientas:** script de consolidación (hoy `tools/build_hosted.py`), Claude.ai Projects, ChatGPT Projects/GPTs

### 2026-08-26 · caso-mantenimiento-04 · guille

- **Qué se hizo:** Incorporación de referencias nuevas como candidatos de aprendizaje y luego como referencias: acceso de bots de IA (entrenamiento frente a recuperación, `robots.txt`, `llms.txt`), cadencia del keyword research (fundacional, revisión del mapa, minería de oportunidad), mapa temático (3 niveles y filtro de 4 dimensiones), metodología de Densidad de Señales (taxonomía, KPI beta, roadmap 30-60-90), schema priorizado para citación en IA (seis tipos, `@graph`, retiro de los rich results de FAQPage y HowTo), patrón de automatización de keywords de oportunidad (IA + Search Console + CMS) y las dos rutas de keyword research asistido (local y alojada).
- **Salió bien:** Registrar cada aporte como candidato con su fuente antes de convertirlo en referencia; etiquetar siempre el estado de la evidencia (propia, primaria, tercero, hipótesis).
- **Salió mal / incidencia:** Se descartó una técnica (enmascarar enlaces con JavaScript en lugar de `nofollow`) por obsoleta; quedó registrada como descartada.
- **Regla candidata:** ninguna
- **Herramientas:** `capture_learning.py`, fuentes primarias de Google y publicaciones de la agencia

### 2026-09-20 · caso-migracion-01 · guille

- **Qué se hizo:** Migración de dominio de un sitio WordPress con Bricks (23 artículos): auditoría del enlazado interno, medición de Search Console cruzando página y consulta, y refuerzo de la entidad con los identificadores del registro mercantil en los términos y en el schema `Organization`.
- **Salió bien:** (1) El bloque «Artículos relacionados» sin taxonomía devolvía siempre los 3 posts más recientes; se sustituyó por grupos temáticos definidos a mano y relleno con pilares, sin crear etiquetas públicas (huérfanas 5 a 1, concentración máxima 23 a 10, alcanzables desde la home 20/33 a 32/33). (2) Cruzar `query` + `page` desmontó una hipótesis propia: el 68 % de las impresiones de la página estrella estaba anonimizado. (3) Un mu-plugin con el filtro `rank_math/json_ld` añadió `legalName`, `taxID` y `foundingDate`, que el plugin SEO no ofrece.
- **Salió mal / incidencia:** Se presentó como demostrado que ampliar la cobertura léxica sube posiciones durante tres documentos, sin haber calculado el porcentaje anonimizado; la página con cobertura completa seguía en posición 23. Sin resultado de posicionamiento aún (el dominio cambió el día anterior).
- **Regla candidata:** (a) Antes de atribuir un enlazado interno pobre a falta de enlaces editoriales, auditar la consulta del bloque de relacionados y medir la **distribución** de entrantes, no la media. (b) Nunca atribuir el rendimiento de una página a las consultas visibles sin calcular `anonimizado % = 1 − (impresiones query+page ÷ impresiones page)`; por encima de ~30 % la inferencia no es defendible. (c) Sustituir «empresa legalmente constituida» por identificadores verificables, con consistencia carácter por carácter entre términos y schema. Las tres: un solo sitio, sin repetir.
- **Herramientas:** WordPress + Bricks, RankMath, Search Console API, crawl propio del grafo de enlaces

### 2026-09-21 · caso-local-rotulos-01 · guille

- **Qué se hizo:** Auditoría SEO de un sitio de rótulos comerciales con páginas servicio-ciudad en serie (WordPress + Elementor): triage de 36 problemas de Screaming Frog verificados contra la fuente de verdad (`_elementor_data` por REST) y medición del texto exclusivo frente al de plantilla en 51 páginas.
- **Salió bien:** Abrir los ítems en vez de fiarse del recuento (de 36 problemas: 21 reales, 2 de servidor, 1 sin verificar, 2 informativos, 10 artefactos); medir entre páginas (0 % de texto exclusivo en servicio-ciudad; una FAQ de otro servicio copiada en 47 de 51 páginas); cruzar con demanda propia y con la SERP.
- **Salió mal / incidencia:** Descarté «errores ortográficos en 250/250 páginas» como falso positivo sin abrir un solo error; al exportar los 3.009 casos aparecieron defectos reales (caracteres corruptos en el consentimiento de un formulario, entidades HTML doble-escapadas, una errata en un titular). La SERP se midió con un proxy (DuckDuckGo/Bing) porque Google bloqueó y no se eludió.
- **Regla candidata:** (a) Un «falso positivo» sin abrir es una suposición: un filtro que marca casi el 100 % de las páginas es ruido o defecto de plantilla, y se distingue abriendo ítems, ordenados por baja frecuencia. (b) Medir el texto exclusivo (nombres de ciudad neutralizados) antes de publicar páginas locales en serie; «cero impresiones» en un borrador no prueba falta de demanda. Un solo sitio, sin repetir.
- **Herramientas:** Screaming Frog (skill externa `screaming-frog-seo`), REST de WordPress, Search Console

### 2026-10-03 · caso-home-01 · guille

- **Qué se hizo:** Optimización técnica del rendimiento de un sitio Astro SSG: servicio de imágenes (sharp) con tope de calidad ≤ 72 y de 100 KB por variante, y una sola hoja CSS.
- **Salió bien:** Las imágenes bajaron de 31 a 11 MB; con un solo CSS (`cssCodeSplit: false`) el Lighthouse móvil subió de 89 a 96 en producto y de 91 a 98 en contacto.
- **Salió mal / incidencia:** `inlineStylesheets: always` empeoró el TBT (+170 a +500 ms); el LCP simulado de Lighthouse varía ~1 s entre corridas según la carga de la máquina.
- **Regla candidata:** Medir Lighthouse varias veces antes de comparar y no inlinear todo el CSS por defecto. Una sola sesión, un solo sitio.
- **Herramientas:** Astro, sharp, Lighthouse

### 2026-10-13 · caso-mantenimiento-05 · guille

- **Qué se hizo:** Integración de `web-go-high-level-ia` como sub-skill de esta skill: sección en `SKILL.md` sobre el SEO que se implementa dentro del constructor de IA de GoHighLevel (`head()` por ruta, un `h1`, `noindex` provisional, `alt` + `width/height` con CDN que renombra archivos, `og:image` absoluta, medición por `data-track`).
- **Salió bien:** Dejar clara la frontera: esta skill decide qué se escribe y se indexa, la sub-skill cómo se construye y se transfiere.
- **Salió mal / incidencia:** Nada relevante.
- **Regla candidata:** ninguna
- **Herramientas:** `web-go-high-level-ia`

### 2026-10-15 · caso-mantenimiento-06 · guille

- **Qué se hizo:** Integración de `rea-reverse-engineer` como skill de apoyo para entender competidores y referencias (outline, title/meta/canonical/hreflang, tipos de JSON-LD, HTML crudo frente a renderizado, peso, terceros), nivel N1 por defecto.
- **Salió bien:** Contrato claro: devuelve una ficha observado / inferido / desconocido y no sustituye a Screaming Frog ni a las fuentes primarias.
- **Salió mal / incidencia:** Nada relevante.
- **Regla candidata:** ninguna
- **Herramientas:** `rea-reverse-engineer` (`scripts/web_probe.py`)

### 2026-10-16 · caso-mantenimiento-07 · guille

- **Qué se hizo:** Migración de la skill al repo gui-skills como fuente canónica: Obsidian pasa a ser opcional (Paso 0 lee HANDOFF/HANDSHAKE y `memoria/`; scripts con respaldo a `memoria/`), `install.py` deja de refrescar desde la bóveda y pasa a crear enlaces, `screaming-frog-seo` queda como skill opcional, se anonimizó el contenido y se creó `hosted-src/` con `tools/build_hosted.py` para generar la versión web.
- **Salió bien:** Los scripts funcionan sin bóveda (probados con un HOME temporal) y con bóveda (de prueba); `capture_learning.py` se niega a escribir en el repo texto con términos de la lista privada, correos o rutas personales.
- **Salió mal / incidencia:** El paquete `seo-content-system.skill` de la fuente estaba desfasado (9 archivos distintos de las carpetas) y no se migró. La fuente y la copia instalada coincidían en todos los archivos de texto.
- **Regla candidata:** Un paquete empaquetado (`.skill`, `.zip`) no se versiona junto a sus fuentes: se genera al publicar.
- **Herramientas:** Python 3.12, `tools/build_hosted.py`

### 2026-10-22 · caso-local-rotulos-01 · guille

- **Qué se hizo:** Reducción de pSEO local por filtro geográfico: 18 páginas de 12 ciudades fuera del radio de servicio (>140 mi de la base) redirigidas con 301 por snippet template_redirect (ciudad -> hub de ubicaciones, hija -> página de servicio equivalente), pasadas a borrador, 16 borradores sobrantes a papelera con respaldo, hub de ubicaciones depurado. Sitemap de páginas 70 -> 52.
- **Salió bien:** Kit preparado semanas antes en modo dry con CSV de impresiones, enlaces entrantes y destino; verificación en vivo 18/18 301 antes de pasar a borrador; destinos comprobados 200; sitemap y llms.txt revisados después.
- **Salió mal / incidencia:** El modo de papelera recalculó la lista tras el paso a borrador y envió también las 18 páginas recién retiradas; se restauró al minuto con su slug original. Incidencia: Kits con varios pasos que recalculan el estado vivo: un paso posterior puede reclasificar lo que cambió el anterior. Excluir siempre lo tocado por pasos previos (archivo de estado).
- **Regla candidata:** En retiradas por 301 + borrador, la redirección debe ir por ruta (template_redirect) y no depender de que la página exista; verificar 301 en vivo antes de despublicar.
- **Herramientas:** WordPress REST, Code Snippets REST, Yoast sitemap, curl

### 2026-10-22 · caso-local-rotulos-01 · guille

- **Qué se hizo:** Enlazado interno ciudad -> hijas ciudad x servicio: línea de enlaces con ancla descriptiva en el hero de 6 páginas de ciudad (8 enlaces de contenido), verificada en público; línea base de Search Console guardada para medir a 2/4/8 semanas.
- **Salió bien:** Widget clonado del párrafo vecino para heredar estilo; script idempotente con respaldo y reversión; descubierto que el endpoint REST de caché de Elementor equivale a regenerar y permite verificar en público sin intervención.
- **Salió mal / incidencia:** nada relevante
- **Regla candidata:** Tras editar _elementor_data por API, limpiar la caché con DELETE elementor/v1/cache antes de verificar el HTML público (sin ella el público sigue con la versión vieja).
- **Herramientas:** no indicadas

### 2026-10-22 · caso-local-rotulos-01 · guille

- **Qué se hizo:** Enlazado interno hub-and-spoke: bloque de lectura relacionada (título + lista de enlaces) en 18 páginas de servicio/ciudad/home hacia 21 posts (42 enlaces, 2 páginas por post, anclas descriptivas) y enlace de vuelta a su servicio en los 6 posts que no lo tenían.
- **Salió bien:** Medición previa del estado real (15 de 21 posts ya enlazaban) evitó duplicar enlaces; una página piloto con revisión visual antes de aplicar al resto; scripts idempotentes con respaldo; verificación en público 42/42 tras limpiar caché de Elementor por API.
- **Salió mal / incidencia:** La primera comprobación pública usó un patrón de URL equivocado (los posts viven en /blog/) y dio 18 falsos fallos; se corrigió el chequeo, no las páginas.
- **Regla candidata:** Al verificar enlaces nuevos, derivar el patrón de URL de los permalinks reales (posts bajo /blog/) y comprobar primero una página a mano antes de automatizar el chequeo.
- **Herramientas:** no indicadas

### 2026-10-22 · caso-local-rotulos-01 · guille

- **Qué se hizo:** Unificación de perfiles sociales (entidad de marca): corregidos en Elementor (bloques de datos estructurados LocalBusiness, iconos y plantillas) y en los ajustes del plugin SEO (sameAs de Organization) a las cuentas oficiales confirmadas por el cliente; verificado en 11 páginas públicas.
- **Salió bien:** Escaneo previo de todo el contenido y del sameAs público para saber qué estaba mal y dónde; validación de JSON antes de escribir evitó guardar un bloque roto; verificación final por páginas.
- **Salió mal / incidencia:** Al probar el endpoint de perfiles sociales del plugin SEO con solo la red a cambiar, se reinició el resto de redes; se restauró en segundos con la lista completa. Incidencia: El endpoint de configuración de perfiles sociales del plugin SEO reemplaza lo no enviado: enviar siempre la lista completa y comprobar el sameAs público antes y después.
- **Regla candidata:** Antes de escribir ajustes globales del plugin SEO por API, tomar foto del sameAs público y enviar el conjunto completo, no solo el campo a corregir.
- **Herramientas:** no indicadas

### 2026-10-23 · banco-pruebas-actualizacion-v1-5-0 · guille

- **Qué se hizo:** Cierre y publicacion del borrador v1.5.0: segunda y tercera pasada de ClickUp/Obsidian/Drive/Sheets integradas, 5 referencias nuevas y 18 ampliadas con secciones [ClickUp 2]/[Sheets 2]/[Drive 2], 16 plantillas nuevas, hosted regenerada, y resueltas las decisiones pendientes de Guille (tope de imagen unificado a <=100KB en drive-deliverables-and-guidelines.md, rutas personales de HANDOFF/HANDSHAKE marcadas como excepcion con privacy-scan: ignore, rangos de title/meta confirmados sin conflicto).
- **Salió bien:** privacy_scan, build_hosted --check y editorial_lint quedaron limpios antes de publicar; las decisiones ambiguas se resolvieron con Guille antes de tocar texto en vez de asumirlas.
- **Salió mal / incidencia:** El trabajo quedo repartido en varias sesiones sin commit durante dias (1.3/1.4/1.5), lo que acumulo 92 archivos sin guardar y obligo a reconstruir el contexto de las decisiones pendientes desde el HANDOFF.
- **Regla candidata:** Cuando una actualizacion de skill deja pendientes de decision explicitos en el HANDOFF, resolverlos y registrarlos en una entrada propia antes de log_job/publish_job, nunca asumirlos ni publicarlos en silencio.
- **Herramientas:** no indicadas

### 2026-10-28 · banco-pruebas-redaccion-blog · guille

- **Qué se hizo:** Las 8 reglas de redaccion de articulos de blog (comillas rectas, titulo con numero real y ano, dato verificado con fuente, un solo JSON-LD con @graph, foco local, estructura escaneable, voces reales y citas de libros consultados de forma legitima) pasaron del cuerpo de SKILL.md a references/blog-article-writing-rules.md; SKILL.md conserva un resumen y el enlace; la version web alojada se regenero con ese archivo
- **Salió bien:** Mover el bloque a una referencia hizo que llegue tambien a la version para ChatGPT (el mapa de conocimiento no leia el cuerpo de SKILL.md)
- **Salió mal / incidencia:** El cambio original solo estaba en SKILL.md y la version alojada decia AL DIA sin contenerlo Incidencia: build_hosted.py --check no detecta reglas que viven solo en el cuerpo de SKILL.md
- **Regla candidata:** Toda regla que deba llegar a la version alojada va en un archivo de references/ listado en hosted-src/knowledge-map.json, no solo en SKILL.md
- **Herramientas:** Claude Code, tools/build_hosted.py

### 2026-10-29 · caso-seo-sitio-servicios-01 · guille

- **Qué se hizo:** A partir de una auditoría SEO técnica y de contenido de un sitio de servicios (75/100, técnicamente sano, sin tráfico por servicios) se derivaron las ocho causas raíz y se añadió una puerta: nueva referencia service-site-seo-gate.md, script site_seo_gate.py (estático y --live) con 16 pruebas, principios 23 a 27, modo gate y versión 1.6.0 (hosted regenerada). Las correcciones del propio sitio se prepararon aparte en una subida aislada.
- **Salió bien:** El script reproduce sobre el build real los hallazgos que el linter del proyecto no veía: canibalización por frase raíz entre servicios, artículo frente a servicio y el host con www que responde 200 en vez de 301. Tras las correcciones, el grupo de canibalización entre servicios desaparece. Se distinguieron falsos positivos de alt (alt vacío correcto en avatar y póster con aria-label).
- **Salió mal / incidencia:** La auditoría concluyó «sin datos» porque una cuenta no tenía acceso, mientras otra credencial del dueño sí leía Search Console y GA4; y un site: en otro buscador se leyó como baja indexación cuando la inspección de URL ya había mostrado todo indexado. El linter del proyecto exigía solo unicidad exacta de la keyword y pasaba con 0 avisos. La similitud de aperturas del script es léxica (no semántica) y queda como candidato. Incidencia: Git Bash convierte --ruta /blog/ en una ruta de Windows: el script acepta blog/ y la referencia lo documenta. La regla del .htaccess no se pudo probar en LiteSpeed desde la máquina local.
- **Regla candidata:** Una frase raíz y una intención por URL; el host canónico se resuelve con 301 en el servidor y se verifica con las cuatro variantes (candidata: se valida cuando se repita en otro sitio).
- **Herramientas:** site_seo_gate.py, build_hosted.py, privacy_scan.py

### 2026-10-29 · caso-seo-sitio-servicios-01 · guille

- **Qué se hizo:** Se completó el triage del spam de enlaces entrantes: se comprobó que la API de Search Console no expone enlaces, que la inspección de URL da solo una muestra (todas internas) y que Bing puede devolver 0 enlaces; se añadió un generador de archivo de desautorización por dominio con CSV de revisión.
- **Salió bien:** El generador separa la granja evidente (extensión barata + nombre y texto de SEO/backlinks) de un sitio editorial; la referencia ahora dice de dónde sale la lista completa (exportación) y qué no sirve.
- **Salió mal / incidencia:** No fue posible listar las URL de la granja sin una exportación de la herramienta de pago o del informe de enlaces de Search Console.
- **Regla candidata:** ninguna
- **Herramientas:** disavow_desde_exportacion.py

### 2026-10-30 · banco-pruebas-seo-skills-terceros · guille

- **Qué se hizo:** Integradas nueve fuentes de SEO Skills (auditoria con puntuacion, robots.txt, HTML renderizado, title y metadescripcion, imagenes, enlazado, clusteres) como cuatro referencias nuevas y tres ampliadas, version 1.7.0; corregido el ejemplo de Allow por bot de IA en ai-crawler-access
- **Salió bien:** Metodologia reformulada con fuente y fecha en cada archivo, conflictos de umbrales resueltos (100 KB de Guille, regla del cliente), hosted regenerada, enlaces y privacidad sin hallazgos
- **Salió mal / incidencia:** Los umbrales y la lista de 22 bots son criterio de un tercero sin licencia declarada y no se verificaron; el rastreo con Cloudflare no se probo; ningun script de la fuente se implemento
- **Regla candidata:** Un bot con grupo propio en robots.txt ignora el grupo *: no escribir Allow por bot, repetir las rutas sensibles si hay grupo propio
- **Herramientas:** no indicadas

### 2026-11-06 · caso-migracion-01 · guille

- **Qué se hizo:** Auditoría SEO completa y solo lectura de un sitio WordPress + Bricks + Rank Math de un nicho YMYL (trading automatizado), seis semanas después de la migración de dominio: 47 URLs publicadas (35 entradas y 12 páginas), API REST de WordPress y de Rank Math, rastreo con Screaming Frog por línea de comandos, Ahrefs (Site Audit, Overview, dominios de referencia) y Search Console (Rendimiento e Indexación). Puntaje 70 con un crítico abierto (sin aviso de riesgo ni política de datos). Después se aplicaron, de una en una y con aprobación escrita, ocho correcciones: fuente oficial enlazada con 404 en 25 entradas, rel sponsored en los enlaces de afiliado, texto alternativo en imágenes informativas, sitemap, activación de LiteSpeed Cache con ajustes seguros, imagen social por defecto, migas de pan sin redirección y relacionados por grupos. También se subió un disavow de 805 dominios con la propiedad de prefijo de URL.
- **Salió bien:** (1) Cada cambio llevó copia previa, simulación y relectura del servidor, y se verificó en las 47 páginas con parámetro anticaché; ninguno rompió una página. (2) Al activar la caché de página se acortó el TTL a 6 h porque los formularios de la página llevan nonce de 12 a 24 h; la API REST y los usuarios con sesión se dejaron fuera de caché. (3) La causa de los 14 artículos fuera del sitemap era un archivo de caché de Rank Math congelado, no una configuración: se encontró leyendo el servidor, no adivinando.
- **Salió mal / incidencia:** (1) Afirmé que 211 referencias de imagen no tenían alt: Screaming Frog junta alt vacío y atributo ausente. En el HTML real 15 de 17 imágenes ya tenían alt vacío (decorativas, correcto) y solo 2 carecían del atributo. Se corrigió el informe y la matriz. (2) Guardar los ajustes del sitemap, vaciar los datos transitorios y guardar entradas por la API no regeneraron el sitemap; perdí tiempo en esas tres vías antes de mirar el servidor. (3) El PageSpeed sin clave devolvió cuota agotada: los Core Web Vitals quedaron sin evaluar. Incidencia: El servidor tiene Python 3.6 (sin capture_output). El ayudante askpass del proyecto falla porque la ruta tiene espacios. El servidor cortó una conexión una vez tras un lote de peticiones; con pausas y reintentos funcionó.
- **Regla candidata:** (a) Si el sitemap de Rank Math queda congelado, los botones del panel no lo regeneran: hay que borrar, con copia, los XML de la carpeta uploads/rank-math. (b) Antes de contar imágenes sin alt, distinguir alt vacío de atributo ausente en el HTML real; el rastreador no lo separa. (c) Con caché de página activa, el TTL debe ser menor que la vida del nonce de los formularios. (d) Un bloque de artículos relacionados por grupos fijos deja islas: comprobar los enlaces entrantes tras añadir artículos.
- **Herramientas:** WordPress REST, Rank Math (smm), Screaming Frog CLI, Ahrefs, Search Console, WP-CLI por SSH, LiteSpeed Cache

### 2026-11-08 · caso-migracion-01 · guille

- **Qué se hizo:** Se añadió la línea de producción de artículos de blog (references/blog-production-line.md: parámetros por proyecto, esqueleto, componentes, puertas, flujo y derivados), el kit assets/blog-kit (constructor del bloque único de schema y fragmento de fusión con el plugin de SEO) y la puerta scripts/check_schema_single_block.py con 10 pruebas. SKILL.md 1.8.0 con el bloque OBLIGATORIO de schema en un solo bloque y de usar la misma línea de producción cuando se pidan blogs; la regla 4 de redacción pasó a puerta que bloquea; versión alojada regenerada.
- **Salió bien:** El verificador falla como debe contra una página real con 3 bloques JSON-LD y pasa con un grafo conectado; el constructor es idempotente; los 16 lotes locales del caso pasaron de 2 bloques sueltos a 1 en el cuerpo y el QA del proyecto ahora lo exige.
- **Salió mal / incidencia:** La fusión con el plugin de SEO está escrita pero NO instalada ni probada en un WordPress vivo: las 16 páginas publicadas siguen con 3 bloques JSON-LD hasta que el dueño apruebe instalarla. Con python -I la consola de Windows rompía la salida del verificador (se arregló reconfigurando stdout). Incidencia: La regla de un solo bloque ya estaba en las reglas de redacción desde 2026-10-26, pero el caso de origen emitía FAQPage y VideoObject sueltos y ninguna puerta lo detectaba.
- **Regla candidata:** En cada auditoría de schema, contar los scripts JSON-LD del HTML servido y no solo validar cada uno por separado.
- **Herramientas:** check_schema_single_block.py, assets/blog-kit, build_hosted.py

### 2026-11-12 · caso-ds-02 · guille

- **Qué se hizo:** Se copió la skill (sin investigación ni cachés) dentro del proyecto de un sitio web ya publicado y se creó un agente seo que la usa; no se ejecutó investigación SEO nueva en esta tarea.
- **Salió bien:** Empaquetado portable: la skill viaja con el proyecto y un LEEME explica qué partes del protocolo no aplican en una PC sin el repo.
- **Salió mal / incidencia:** nada relevante
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-keyword-research · guille

- **Qué se hizo:** 1.9.0: keyword research avanzado a partir de 7 tutoriales y de una revisión de herramientas gratuitas; referencias nuevas de SERP y competidores y de herramientas sin coste; scripts kwr_* con pruebas y plantillas CSV
- **Salió bien:** Repartir aprendizaje, herramientas e integración entre IA distintas y revisar la integración con otra IA: la segunda revisión halló 8 fallos reales que las pruebas propias no veían
- **Salió mal / incidencia:** La primera versión descartaba keywords sin parámetro configurado y con SERP incompleta; corregido. Sin probar todavía en un proyecto real ni con conectores MCP
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-keyword-research · guille

- **Qué se hizo:** 1.10.0: modo exploración (diagnóstico o descubrimiento) y correcciones de la primera prueba real: métricas de Search Console sin pérdidas al deduplicar, procedencia de la SERP, tipo servicio y extractor de Search Console de solo lectura
- **Salió bien:** Probar la skill en un sitio real mostró lo que las pruebas no veían, y explorar demanda y competidores en paralelo dio temas nuevos
- **Salió mal / incidencia:** La 1.9.0 no ofrecía descubrimiento y el primer encargo quedó anclado en lo ya conocido; unir variantes perdía impresiones. Falta usar el modo exploración en una sesión nueva
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-redes-sociales · guille

- **Qué se hizo:** conexiones en los dos sentidos con la skill de redes; la versión web trae guía mínima de redes y ya no tiene enlaces rotos
- **Salió bien:** Buscar primero las coincidencias entre skills y pedir una segunda revisión a otra IA encontró conexiones anotadas que no existían
- **Salió mal / incidencia:** Sin probar en un caso real; la puerta de la primera versión dejaba cambiar medios después de aprobar el texto
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · banco-pruebas-ciclo-seo · guille

- **Qué se hizo:** 1.12.0: ciclo SEO; la exploración pasa a la estrategia con decisión del dueño, hay revisión mensual y trimestral, registro y lista de temas vistos
- **Salió bien:** amplía la cadencia que ya existía sin duplicarla; 85 pruebas, versión web al día y enlaces sin roturas
- **Salió mal / incidencia:** sin probar en un proyecto real; la batería completa tardó unos 19 minutos
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-26 · qa-skill-seo-1-12-1 · Grok Bot (SEO Master)

- **Qué se hizo:** QA de la 1.12.0 (commit a7d46e2) pedida por el dueño y correcciones 1.12.1, sin commit ni publicación. Revisión de solo lectura con Claude Team CLI; correcciones aplicadas desde el box con Python (UTF-8). Respaldo previo: D:\guille-diseno\_respaldos\seo-content-system-v1.12.0-2026-12-26-pre-qa. <!-- privacy-scan: ignore -->
- **Salió bien:** se corrigieron cinco defectos: la frase «un artículo nuevo al mes sin autorización extra» (blog-production-line §7) ahora aclara que publicar exige aprobación escrita; el extractor de Search Console ya no deja escribir la salida dentro de la skill por un nombre «..x» o por un enlace, ni dentro del repo, ni sobre la credencial; proporcion_domina con tres decimales; redacción de la revisión trimestral alineada con la tabla por tipo de sitio; conteos de HANDSHAKE y modos del prompt web. Pruebas en Windows: test_kwr 150, GSC 31, schema 10, disavow 4, site_seo_gate 16, sin fallos; versión web regenerada y al día; privacy_scan sin hallazgos.
- **Salió mal / incidencia:** no se hizo commit ni push (no pedido). La copia del box estaba en 1.5.0.
- **Regla candidata:** ninguna
- **Herramientas:** Python 3.12, Node, tools/build_hosted.py, tools/privacy_scan.py

### 2026-12-26 · qa-skill-seo-1-12-1-verificacion · Grok Bot (SEO Master)

- **Qué se hizo:** verificación de solo lectura de la 1.12.1 con Claude Pro CLI y ajustes menores: el extractor de Search Console rechaza una salida que sea un enlace (también a un archivo aún inexistente) y solo trata como repo una carpeta con .git; la revisión trimestral de sitios pequeños y la columna de entregables remiten a la tabla por tipo de sitio para el mapa; HANDSHAKE «Última actualización» menciona la 1.12.1. El respaldo de 1.12.0 se movió fuera del repo, a D:\guille-diseno\_respaldos\seo-content-system-v1.12.0-2026-12-26-pre-qa. <!-- privacy-scan: ignore -->
- **Salió bien:** Pro confirmó los cinco puntos y que no se revirtió ninguna decisión del dueño.
- **Salió mal / incidencia:** sigue sin commit ni publicación (decide el dueño).
- **Regla candidata:** ninguna
- **Herramientas:** Python, Node, tools/build_hosted.py

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
| Auditar la consulta del bloque «relacionados» y medir la distribución de enlaces entrantes (no la media) antes de culpar a la falta de enlaces editoriales | caso-migracion-01 | candidata: un solo caso, sin resultado de posicionamiento; revisar 2026-12-20 |
| No atribuir el rendimiento de una página a sus consultas visibles sin calcular el % anonimizado (por encima de ~30 % no es defendible) | caso-migracion-01, caso-local-rotulos-01 | candidata: se repitió el método en dos sitios; falta contrastar en un sitio de mayor volumen; revisar 2026-12-20 |
| Identificadores del registro mercantil (razón social, NIT, fecha, representante) en términos y schema `Organization`, consistentes carácter por carácter | caso-migracion-01 | candidata: sin medir; repetir en otro proyecto del sector antes de promover; revisar 2026-11-20 |
| Un «falso positivo» sin abrir es una suposición: abrir los ítems de los filtros que marcan casi todas las páginas | caso-local-rotulos-01 | candidata: una auditoría; revisar 2026-12-21 |
| Medir el texto exclusivo antes de publicar páginas locales en serie | caso-local-rotulos-01 | candidata: un sitio, SERP por proxy; revisar 2026-12-21 |
| Tope de 100 KB por variante de imagen y un solo CSS mejoran el Lighthouse móvil en Astro; no inlinear todo el CSS | caso-home-01 | candidata: una sesión, un sitio; revisar 2026-11-02 |
| Con la keyword ya en slug, title y H1 y aun así en posición 25-31, reescribir títulos no mueve la posición: el cuello de botella es profundidad y autoridad | caso-migracion-01, caso-local-rotulos-01 | candidata: coincide en dos sitios; sin medir resultado |
| En retiradas por 301 + borrador, la redirección debe ir por ruta (template_redirect) y no depender de que la página exista; verificar 301 en vivo antes de despublicar. | caso-local-rotulos-01 | candidata |
| Tras editar _elementor_data por API, limpiar la caché con DELETE elementor/v1/cache antes de verificar el HTML público (sin ella el público sigue con la versión vieja). | caso-local-rotulos-01 | candidata |
| Al verificar enlaces nuevos, derivar el patrón de URL de los permalinks reales (posts bajo /blog/) y comprobar primero una página a mano antes de automatizar el chequeo. | caso-local-rotulos-01 | candidata |
| Antes de escribir ajustes globales del plugin SEO por API, tomar foto del sameAs público y enviar el conjunto completo, no solo el campo a corregir. | caso-local-rotulos-01 | candidata |
| Cuando una actualizacion de skill deja pendientes de decision explicitos en el HANDOFF, resolverlos y registrarlos en una entrada propia antes de log_job/publish_job, nunca asumirlos ni publicarlos en silencio. | banco-pruebas-actualizacion-v1-5-0 | candidata |
| Toda regla que deba llegar a la version alojada va en un archivo de references/ listado en hosted-src/knowledge-map.json, no solo en SKILL.md | banco-pruebas-redaccion-blog | candidata |
| Una frase raíz y una intención por URL; el host canónico se resuelve con 301 en el servidor y se verifica con las cuatro variantes (candidata: se valida cuando se repita en otro sitio). | caso-seo-sitio-servicios-01 | candidata |
| Un bot con grupo propio en robots.txt ignora el grupo *: no escribir Allow por bot, repetir las rutas sensibles si hay grupo propio | banco-pruebas-seo-skills-terceros | candidata |
| (a) Si el sitemap de Rank Math queda congelado, los botones del panel no lo regeneran: hay que borrar, con copia, los XML de la carpeta uploads/rank-math. (b) Antes de contar imágenes sin alt, distinguir alt vacío de atributo ausente en el HTML real; el rastreador no lo separa. (c) Con caché de página activa, el TTL debe ser menor que la vida del nonce de los formularios. (d) Un bloque de artículos relacionados por grupos fijos deja islas: comprobar los enlaces entrantes tras añadir artículos. | caso-migracion-01 | candidata |
| En cada auditoría de schema, contar los scripts JSON-LD del HTML servido y no solo validar cada uno por separado. | caso-migracion-01 | candidata |

## 2026-10-23 · Actualización a 1.3.0
- Se instala seo-content-system 1.3.0 (marcas [ClickUp], [Obsidian], [Sheets] y [Drive]): nuevas referencias, plantillas en assets/templates y docs/CAMBIOS.md + docs/INVESTIGACION-CLICKUP-SEO.md.
- Respaldo de 1.2.0: D:\guille-diseno\skills\_respaldos\seo-content-system-v1.2.0-2026-10-23. <!-- privacy-scan: ignore -->
- Plantillas de proyecto: D:\guille-diseno\skills\seo-plantillas-proyecto. <!-- privacy-scan: ignore -->


## 2026-10-23 · Actualización a 1.4.0
- Revisión externa de solo lectura de la skill completa; informe fuera del repo (carpeta de revisiones del usuario).
- Aplicado: principios 18-20 (retiro de datos, roadmap como «próximamente», schema sin marcadores, sin `Offer` vacío, sin duplicar el grafo de Rank Math); paso 2 (investigar carpeta y sitio antes de preguntar); paso 8 (higiene de archivos en PowerShell, YMYL); editorial-quality-gates §8-10; schema-markup-for-ai-citation (productos sin precio, plugins SEO y ajustes globales); structured-data (validación); technical-audit-by-finding (riesgo y ámbito, entrega completa con brief por hallazgo); task-brief y audit-findings-matrix.csv con riesgo, ámbito, reversión, verificación y brief; notas en technical-seo-guidelines y drive-deliverables; manifest 1.4.0.
- Pendiente de decisión de guille: rutas personales en la entrada 1.3.0 (bloquean privacy_scan), regenerar versión hosted (knowledge-map sin las plantillas nuevas), tope de imagen 100 KB frente a 150 KB, unificar rangos de title/meta y escalas de prioridad/estado, flag `--sin-chequeo-privacidad` de capture_learning.py, script nuevo de chequeo de entregables, fusiones y borrados propuestos. No se hizo commit.

## 2026-10-23 · Limpieza de menciones de credenciales
- Se retiraron de la documentación de la skill y del paquete de investigación las frases que describían dónde había credenciales en texto plano; se sustituyeron por un hallazgo genérico (usar gestor de contraseñas, nunca copiarlas a entregables). Re-escaneo sin valores. No se hizo commit.


## 2026-10-23 · Segunda pasada ClickUp + Obsidian + Drive (versión 1.5.0, borrador sin commit)

**Qué se hizo**
- Sobre la 1.4.0 se hizo una segunda lectura de ClickUp con 6 agentes de solo lectura por bloques de listas (agencia propia, clientes recurrentes, B2B/logística, educación, contrato por fases y e-commerce, plantillas GDD y Docs). **Todos quedaron parciales:** el conector de ClickUp tiene un tope de 1.000 llamadas/día para todo el workspace y se agotó a mitad de la lectura (se reinicia unas 15 h después).
- Se leyeron además 5 notas de Obsidian que habían quedado pendientes (modelo de priorización, checklist de publicación, flujo editorial, diagnóstico de caídas, prompt de auditoría con rastreador para WordPress + Elementor).
- Se lanzaron 2 agentes de lectura de Drive/Sheets/Docs/Slides con los enlaces que dejaron los agentes de ClickUp. **No se sabe si terminaron** cuando se cortó la sesión: sus salidas esperadas son `drive-A.md` y `drive-B.md` (ver «Dónde está todo»). No están integradas.

**Referencias nuevas (en `references/`)**: `contract-phases-and-scope-control.md`, `launch-checklist-new-site.md`, `ecommerce-seo-multicountry.md`, `education-program-seo.md`, `measurement-traps-and-diagnosis.md`.

**Referencias ampliadas con una sección `[ClickUp 2]` al final**: `clickup-task-operating-model`, `agency-operating-methodology`, `deindexing-procedure`, `technical-audit-by-finding`, `migration-redirects-and-validation`, `on-page-metadata-and-urls`, `editorial-quality-gates` (§11), `image-seo-and-accessibility`, `analytics-search-console-and-decisions`, `keyword-research-cadence-and-triggers`, `programmatic-and-local-seo`, `internal-linking-and-conversion-paths`, `growth-driven-design-gdd`, `onboarding-and-initial-audit`, `technical-seo-and-indexability`, `editorial-pattern-long-form`, `entity-presence-and-knowledge-graph`, `wordpress-technical-audit-checklist` (trampas de Elementor).
También: `SKILL.md` (versión 1.5.0, principios 21 y 22, índice), `hosted-src/knowledge-map.json` (5 fuentes nuevas) y, fuera del repo, `seo-plantillas-proyecto/AGENTS.md` (ruteo a v1.5.0 y reglas 5-7).

**Lo que NO se hizo (siguiente sesión)**
1. **Integrar Drive/Sheets:** leer `drive-A.md` y `drive-B.md` (si existen) y pasar lo nuevo a `sheets-workbook-templates.md`, `drive-deliverables-and-guidelines.md` y `assets/templates/` (sección E de cada digest trae las acciones «añadir X a Y»).
2. **Cobertura de ClickUp pendiente:** ver `_revisiones/pendientes-clickup-segunda-pasada-2026-10-23.md` (IDs de lista y método). Repartir el cupo: no lanzar 6 agentes a la vez; ≈150 llamadas por lista.
3. **Anexar a `docs/INVESTIGACION-CLICKUP-SEO.md` el §23** (resumen de esta pasada y sus límites) y la entrada 1.5.0 en `docs/CAMBIOS.md` (la entrada ya está redactada abajo en el HANDSHAKE; falta pasarla a CAMBIOS si no quedó).
4. **Validar:** todos los enlaces `references/…` y `assets/…` de `SKILL.md` y de las referencias existen; `python scripts/editorial_lint.py --help`; JSON válidos (`system-manifest.json`, `knowledge-map.json`); búsqueda de privacidad (sin nombres de cliente, dominios, personas, correos, IDs ni credenciales) en los 5 archivos nuevos y en las secciones `[ClickUp 2]`.
5. **Regenerar la versión hosted:** `python <repo>/tools/build_hosted.py` y luego `--check`.
6. **Sincronizar copias:** el clon del repo es la fuente canónica y va por delante de `D:\guille-diseno\skills\seo-content-system-1.4.0` (esa carpeta es una copia de distribución). Pasar el clon a esa carpeta y renombrarla a 1.5.0 si Guille lo aprueba. <!-- privacy-scan: ignore -->
7. **Decisión de Guille antes de publicar:** el clon tiene ~51 archivos sin commit (trabajo 1.3/1.4 sin revisar + esta pasada). No se hizo pull ni commit. Resolver los pendientes de revisión que ya figuraban en HANDSHAKE (rutas personales de la entrada 1.3.0 que bloquean `privacy_scan`, tope de imagen 100 KB frente a 150 KB, rangos de title/meta, etc.). Luego `log_job.py` y `publish_job.py`. <!-- privacy-scan: ignore -->
8. **Registrar en Obsidian** (nota del proyecto y `Auditoría de skills y plugins.md`): el MCP de Obsidian expiró en esta sesión (CONNECT_TIMEOUT); si no responde, escribir directo en la bóveda `D:\guille-diseno\Obsidian`. <!-- privacy-scan: ignore -->

**Dónde está todo**
- Digests anonimizados de ClickUp (carpeta durable, fuera del repo): `D:\guille-diseno\skills\_revisiones\clickup-segunda-pasada\` (`clickup-G1..G6.md`, `clickup-G1..G6-links.txt` sin anonimizar, y `drive-A.md`/`drive-B.md` si llegaron a existir). La sección **H** de cada digest lista las acciones «añadir X a la referencia Y»; las ya aplicadas están en esta entrada; faltan las de menor valor (p. ej. plantillas `gdd-task-brief.md`, `client-content-review-checklist.md`, `pre-launch-audit-checklist.md`, sección de pauta + landing). <!-- privacy-scan: ignore -->
- Pendientes de lectura con IDs: `D:\guille-diseno\skills\_revisiones\pendientes-clickup-segunda-pasada-2026-10-23.md`. <!-- privacy-scan: ignore -->

**Lecciones del proceso**
- La carga masiva de tareas (`task.get_many`) no devuelve descripción (`content` nulo), pero sí `content_size`, checklists, subtareas y adjuntos: sirve para filtrar qué tareas leer a fondo.
- Seis agentes en paralelo agotan el cupo diario del conector antes de terminar; mejor 2-3 agentes con presupuesto explícito.
- Evidencia parcial: lo derivado solo de títulos de tarea se marcó como tal en las referencias.
- Hallazgo de seguridad genérico: nunca guardar credenciales en tareas, documentos ni hojas; usar un gestor de contraseñas, rotar ante cualquier exposición y nunca copiarlas a entregables. Una tarea de informe pide «exagerar» horas (no replicar).

> Actualización de la misma entrada: los agentes de Drive/Sheets sí escribieron salidas (`drive-A.md`, `drive-A-p2.md`, `drive-A-p3.md`, `drive-B.md`, ya copiadas a `_revisiones/clickup-segunda-pasada/`). **No se revisó si están completas ni se integraron**: leer su sección E («NUEVO frente a lo ya cubierto») y su sección F («Límites») antes de aplicar.
> Corrección: el agente de Drive B (`drive-B.md`) fue **detenido antes de terminar**; su digest puede estar incompleto (comprobar si tiene sus secciones E y F). Los de Drive A sí terminaron o dejaron salidas parciales (`drive-A*.md`). Los archivos de Google de los grupos G4-G6 que no se abrieron hay que repetirlos con `clickup-G4/G5/G6-links.txt`.
> Segunda corrección: **los dos agentes de Drive (A y B) fueron detenidos antes de terminar.** Sus archivos (`drive-A.md`, `drive-A-p2.md`, `drive-A-p3.md`, `drive-B.md`, `drive-B-part2.md`, en `_revisiones/clickup-segunda-pasada/`) son **notas incrementales de estructura (sección B), sin las conclusiones E/F ni el cierre**. Úsalos como material en bruto: extraer de ellos lo nuevo frente a `sheets-workbook-templates.md` y `drive-deliverables-and-guidelines.md`, y reabrir con los conectores lo que falte según `clickup-G*-links.txt`.


## 2026-10-23 · Tercera pasada: integración de Drive/Sheets y cierre del borrador 1.5.0

**Qué se hizo**
- **Drive/Sheets integrado.** Los cinco archivos de los agentes de Drive eran notas incrementales de estructura (sin las conclusiones E/F). Se pasó lo nuevo a `references/sheets-workbook-templates.md` §10 (diez bloques) y `references/drive-deliverables-and-guidelines.md` §12. Se retiraron las cifras de clientes (porcentajes de concentración, horas por talla): solo estructura y orden de magnitud.
- **16 plantillas nuevas** en `assets/templates/`: `gdd-task-brief.md`, `client-content-review-checklist.md`, `pre-launch-audit-checklist.md`, `landing-technical-sheet.md` y los CSV `gdd-time-estimates`, `programmatic-landing-inventory`, `programmatic-input-matrix`, `program-approval-matrix`, `program-data-sheet`, `product-input-matrix`, `consolidation-canonical-redirect`, `internal-linking-matrix`, `competitor-matrix`, `client-intake-matrix`, `monthly-request-log`, `ad-copy-by-angle`. Listadas en `SKILL.md`.
- **Sección H de los digests G1-G6:** casi todo estaba ya aplicado. Lo que faltaba se aplicó: las tres plantillas nombradas, `gdd-time-estimates.csv` y una sección «pauta y landing, SEO + CRO y cierre real de entregas» en `conversion-and-content-performance.md`. Las páginas de ranking ya estaban en `editorial-pattern-long-form.md`.
- **Docs:** §23 anexado a `docs/INVESTIGACION-CLICKUP-SEO.md`; la entrada 1.5.0 de `docs/CAMBIOS.md` ya existía y se completó.
- **Hosted:** el `knowledge-map.json` no clasificaba 11 plantillas Markdown (varias de la 1.3/1.4); se añadieron a `11-plantillas.md`. `build_hosted.py` regenerado y `--check` en AL DIA.
- **Validación:** JSON válidos; `editorial_lint.py --help` responde; todos los enlaces `references/`, `assets/` y `scripts/` existen salvo dos que apuntan a skills externas por diseño (`06-seo-en-ghl-ai-studio.md` de `web-go-high-level-ia` y `web_probe.py` de `rea-reverse-engineer`); `privacy_scan` limpio en referencias, plantillas y hosted (solo quedan las rutas personales de HANDOFF/HANDSHAKE).
- **Obsidian:** el MCP no respondió; se registró escribiendo directo en la bóveda (fila en la Auditoría de skills y entrada en la nota del proyecto).

**Lo que NO se hizo**
1. **ClickUp:** el conector seguía en `RATE_LIMIT_EXCEEDED` (1.000/1.000 llamadas, reinicio en unas 14 h), así que no se lanzaron agentes y las listas pendientes siguen igual (archivo de pendientes fuera del repo). Retomar con 2-3 agentes, ≈150 llamadas por lista, empezando por las de prioridad Alta, solo lectura.
2. **Copia de distribución sincronizada** (aprobado por Guille): `robocopy /MIR` del clon a la carpeta antigua y renombrada a `seo-content-system-1.5.0`; diff sin diferencias.
3. **Commit, `log_job` y `publish_job`:** no se ejecutaron. El clon tiene unos 60 archivos sin commit.
4. Los enlaces de Google de los grupos G4-G6 que no se abrieron siguen sin abrir.

**Decisiones de Guille que faltan** (heredadas de la 1.3/1.4): rutas personales de la entrada 1.3.0 y de este HANDOFF/HANDSHAKE que bloquean `privacy_scan`; tope de imagen 100 KB frente a 150 KB; rangos de title/meta y escalas de prioridad/estado; flag `--sin-chequeo-privacidad` de `capture_learning.py`; script de chequeo de entregables; fusiones y borrados propuestos; commit y publicación.

**Lecciones del proceso**
- Un digest cortado (sin secciones E/F) sirve como material en bruto, pero conviene verificar contra lo ya cubierto antes de aplicar: casi toda la sección H de ClickUp ya estaba en la 1.5.0.
- Al clasificar plantillas nuevas hay que actualizar `knowledge-map.json` o `build_hosted.py` falla; hacerlo al crear cada plantilla.

## 2026-10-23 · Correcciones de calidad v1.5.0
- Descripción del frontmatter de `SKILL.md` recortada a ≤1024 caracteres sin quitar disparadores.
- Referencias a archivos de otras skills reescritas indicando la skill externa (`web-go-high-level-ia`, `rea-reverse-engineer`); retirada la mención a un archivo inexistente en `keyword-research-ia-local-desktop.md`.
- Hallazgos de seguridad reescritos en forma genérica (sin ubicaciones). Sin commit.

## 2026-10-23 · Decisiones de Guille antes de publicar v1.5.0
- **Tope de imagen:** confirmado ≤100 KB como regla única. `drive-deliverables-and-guidelines.md` todavía decía "hero 100–150 KB"; corregido a ≤100 KB para que no contradiga `technical-seo-lineamientos-generales.md`.
- **Rutas personales en HANDOFF/HANDSHAKE** (8 hallazgos de `privacy_scan`, rutas de respaldo en el disco de Guille): se publican tal cual — son metadatos de la skill, no datos de cliente.
- **Rangos de title/meta y escalas de prioridad/estado:** sin conflicto real (`on-page-metadata-and-urls.md` ya documenta que la regla del cliente manda sobre los valores por defecto); no requieren cambio.
- **Pendientes de alcance nuevo (quedan para después, sin implementar en esta publicación):** flag `--sin-chequeo-privacidad` en `capture_learning.py`, script de chequeo de entregables, fusiones/borrados de referencias propuestos.
- Con esto, los pendientes heredados de 1.3/1.4/1.5 quedan resueltos o diferidos explícitamente. Lista para `log_job` y `publish_job`.
