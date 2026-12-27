# CAMBIOS v1.12.0 → v1.12.1 (2026-12-26, QA)

Origen: QA pedido por el dueño tras publicar la 1.12.0. No cambia decisiones de versiones anteriores; solo corrige defectos.

- **`references/blog-production-line.md` §7:** «Un artículo nuevo al mes sin autorización extra» podía leerse como permiso para publicar sin aprobación. Ahora dice que entra en el alcance acordado, pero publicarlo sigue exigiendo la aprobación escrita del dueño (coherente con §0.2 y el principio 14).
- **`scripts/gsc_solo_lectura.mjs`:** la comprobación de `--salida` se saltaba con un nombre que empieza por `..` (por ejemplo «..x.csv») y a través de un enlace a la carpeta de la skill. Ahora resuelve la ruta real, rechaza la salida dentro de la skill y, si la skill vive en el repo, dentro del repo; tampoco deja que la salida sea la credencial (o un enlace duro a ella) ni quede dentro de su carpeta si es una carpeta, ni que la salida sea un enlace. La raíz del repo solo cuenta si tiene `.git`. Pruebas nuevas en `test_gsc_solo_lectura.mjs`.
- **`scripts/kwr_veredicto.py`:** `proporcion_domina` con tres decimales («0.625», «0,625») se leía como 625 y se rechazaba. Ahora se lee como decimal. Pruebas nuevas en `test_kwr.py`.
- **`references/seo-strategy-and-maintenance-cycle.md`:** la tabla de la revisión trimestral y la frase de sitios pequeños se alinean con el «Encaje» (exploración, competidores y mapa según la tabla por tipo de sitio; «más seguido» en vez de «frecuencia mayor»).
- **`references/keyword-research-exploration.md`:** se aclara que `--descartes` acepta un solo archivo y que las listas se unen antes.
- **HANDSHAKE.md:** capacidades confirmadas al día (22 modos, 62 referencias, 51 archivos de plantilla). **WEB-ASSISTANT-PROMPT.md:** la lista de modos incluye todos los del flujo maestro.
- **Versión web:** regenerada con `tools/build_hosted.py`.

# CAMBIOS v1.11.0 → v1.12.0 (2026-12-26)

Origen: el dueño pide unir la exploración de keywords con la estrategia SEO y con el mantenimiento mensual o cada tres meses.

- **Nueva `references/seo-strategy-and-maintenance-cycle.md`:** qué pasa con cada grupo de la exploración, decisión del dueño, comprobación de volumen y SERP, URL, mapa temático, OKR, roadmap y calendario; revisión mensual y trimestral con su tabla e informe de una página; sitios con poco tráfico.
- **Temas vistos:** plantilla `assets/templates/keyword-temas-vistos.csv`, compatible con `kwr_limpiar.py --descartes`, para que la siguiente exploración no los repita.
- **Cadencia:** incorpora la exploración y amplía el registro del ciclo. La tabla por tipo de sitio no cambia.
- **Conexiones:** exploración, cadencia y onboarding se apuntan entre sí; modo `review` en `SKILL.md`; la versión web lo incluye.
- **La skill no se ejecuta sola:** se puede pedir un recordatorio programado.
- **Propuestas sin fuente**, marcadas como tales: límite de pruebas abiertas, cómo encaja la cita trimestral con la tabla y qué es «poco tráfico».
- **Sin probar:** ni la revisión mensual, ni la trimestral, ni el paso exploración → plan en un proyecto real.

# CAMBIOS v1.10.0 → v1.11.0 (2026-12-26)

Origen: nace la skill hermana `social-content-system` y el dueño pide que sirvan por separado y también unidas.

- **Tres modos** en `SKILL.md`: solo SEO, solo redes, unidas. Ninguno obliga a cargar la otra skill.
- **Paquete para redes:** qué entrega esta skill al terminar un artículo y qué hace con lo que vuelve de comentarios y mensajes.
- **`social-search-and-copywriting.md` reescrita:** ganchos, llamadas a la acción y adaptación por formato pasan a `social-content-system`. Se conserva la verificación de afirmaciones sobre algoritmos. El nombre del archivo no cambia, para no romper enlaces.
- **Corrección en `blog-production-line.md`:** se quita «Instagram y TikTok no enlazan»; depende de la cuenta y del lugar, y se consulta en `social-content-system`.
- **Mapa de conexiones:** se enlaza `shared/conexiones-skills.md`, fuente única.
- **Guía mínima de redes** dentro de esa referencia, para entornos sin `social-content-system` (búsqueda social, adaptación, gancho, llamada a la acción y puerta de calidad).
- **Versión web:** `build_hosted.py` reescribe los enlaces entre archivos al documento consolidado; lo que no viaja en el paquete queda como texto.
- **Sin probar:** el recorrido artículo → redes → artículo en un caso real, ni el paquete web en un Project limpio.

# CAMBIOS v1.9.0 → v1.10.0 (2026-12-26)

Origen: una revisión de uso real de la 1.9.0 (ocho hallazgos) y una exploración de keywords repartida en tres ejecutores, cuyo método se resume sin datos del caso.

- **Modo exploración:** nueva `references/keyword-research-exploration.md`. Ante un pedido sin alcance claro se declara y ofrece diagnóstico, descubrimiento o ambos. El descubrimiento excluye lo conocido, recorre siete ángulos, mina competidores de la misma liga, cruza en temas, los agrupa (atacar pronto, probar, descartar), dice quién busca y deja al dueño los servicios nuevos. Entrega resumen y hoja (`assets/templates/keyword-exploracion-temas.csv`). Principios 29 y 30.
- **`kwr_limpiar.py`:** ya no pierde métricas de Search Console al deduplicar. Suma solo filas disjuntas de la misma propiedad, periodo, país y dimensiones (por columnas o con `--misma-exportacion`) y recalcula CTR y posición ponderada; si no consta o se solapan, quedan todas con el motivo en `gsc_nota`.
- **SERP con procedencia (cambia el comportamiento):** columnas `motor`, `metodo` y `localizacion_verificada`. Sin ellas (o sin país, o con otro motor) `kwr_veredicto.py` deja `quiza` sin ranking, formato ni autoridad, y `kwr_serp_agrupar.py` no agrupa (`sin_verificar`). **Un `keyword-serp.csv` de 1.9.0 hay que completarlo** para que vuelva a dar veredictos.
- **`kwr_veredicto.py`:** tipo `servicio` (no cuenta como transaccional); parámetro `motor`; columnas `lectura_provisional`, `serp_calidad`, `serp_fuente`, `evidencia` y `limitaciones`. Una lectura escrita a mano no se pisa sin `--forzar` ni se vuelve `ir`.
- **`kwr_expandir.py` (cambia el comportamiento):** por defecto solo frases completas; las abiertas y semilla + letra salen con `--prefijos` y `uso=prefijo`. Admite `plantilla:` con `{semilla}`.
- **Nuevo `scripts/gsc_solo_lectura.mjs`** (Node 18+, sin dependencias, permiso de solo lectura) con `test_gsc_solo_lectura.mjs`: propiedad, fechas y credencial por argumento, paginación, cobertura frente al total y marca «sospechosa, sin confirmar». Probado contra la API real.
- **Entrega:** cada prioridad con país, periodo, fuente y unidad; observado, hipótesis y decisión pendiente por separado.
- **Sin probar:** el modo exploración como lo describe la referencia en un proyecto nuevo.

# CAMBIOS v1.8.0 → v1.9.0 (2026-12-26)

Origen: un contraste de siete videos de keyword research (citados por URL y minuto) y una revisión de herramientas sin pago. Se resumen los métodos, no se copian textos. **Aún sin probar en un proyecto real.**

- **Nueva `references/keyword-research-serp-and-competitors.md`:** encuadre, expansión, minar lo propio y competidores, limpieza, lectura de SERP, veredicto (`ir`, `quiza`, `saltar`, `sin_serp`) con razón, una o dos páginas por URL comunes, priorización, tendencia y brief. Los umbrales son parámetros del proyecto (vacío = no filtra) y lo que es propuesta propia va marcado **[Propuesta]**.
- **Nueva `references/keyword-research-free-tools.md`:** combinación mínima y ampliada, cómo conectar, límites con fecha y estado (probado, doc, NO VERIFICADO). No se automatiza el autocompletado de Google, YouTube ni DuckDuckGo; a terceros no se envían datos de clientes; nada se instala sin permiso.
- **Vigencia en las referencias de IA (local y web):** developer tokens de Google Ads retirados (2026-09-09), Custom Search JSON API (cierra 2027-01-01), Bing Search APIs (retiradas 2025-08-11), SOAP/POX de Bing Webmaster, cuotas de YouTube, URL de Semrush MCP. Campos nuevos en la matriz (`verdict`, `skip_reason`, `serp_page_types`, `serp_weakest_authority`, `authority_metric`, `seasonality`, `buyer_persona`).
- **Scripts (solo biblioteca estándar):** `kwr_expandir.py`, `kwr_limpiar.py`, `kwr_serp_agrupar.py`, `kwr_veredicto.py`, `kwr_fuentes_gratis.py` (Trends RSS y Wikimedia Pageviews), con `kwr_comun.py` y `test_kwr.py`.
- **Plantillas:** `keyword-serp.csv`, `keyword-veredicto.csv`, `keyword-viabilidad.csv`; ejemplo inventado en `assets/examples/kwr/`; el brief suma veredicto y composición de la SERP.
- **SKILL.md:** versión 1.9.0, principio 28 (una sola fuente de volumen), enlaces en el paso 3.5 y en el índice. Mapeo de consultas: URL comunes, falsa long tail, pilar entre los términos genéricos, vista de viabilidad y tipos «herramienta» y «video». Onboarding: encuadre y dos niveles de competidores.
- **Correcciones tras la revisión de Codex (antes de publicar):** ningún descarte sin parámetro configurado (nuevo `saltar_sin_editorial`, vacío por defecto); con datos parciales el veredicto no pasa de `quiza` y dice qué falta (posiciones 1-10 y 1-N); las keywords repetidas con datos contradictorios se rechazan con su línea (`--keywords`, `--grupos`, `--volumenes`) y `kwr_limpiar.py` las marca en `conflicto` o se detiene si cambian de proveedor; posición de SERP solo entera y única; CSV mal formado falla con su línea; `--pares` incluye las parejas con 0 URL comunes; protección de fórmulas tras espacios y saltos de línea; una salida revisada que no se puede leer ya no se sobrescribe; pasos de GSC y SerpApi para Codex.
- **Versión web:** las dos referencias nuevas entran en `09-keyword-research-hosted.md`. `system-manifest.json` pasa de 1.5.0 (desfasado) a 1.9.0.

# CAMBIOS v1.6.0 → v1.7.0 (2026-10-30)

Origen: nueve fuentes de SEO Skills (Jorge Jaramillo): las skills `images` y `basic-audit` del repositorio `jorgejaramillo/seoskills` y las páginas `internal-linking`, `robots`, `crawler`, `no-slop`, `title-generator`, `description-generator` y `keyword-cluster` de `seo-skills.com`. El sitio y el repositorio no declaran licencia: **se reformuló la metodología, no se copiaron textos**, y se cita la fuente en cada archivo. Los umbrales son criterio de su autor y quedan como valores iniciales.

- **Nuevas referencias:** `audit-scoring-and-weights.md` (cinco categorías con peso, deducción por gravedad × confianza, bandas, cuatro niveles de acción), `robots-txt-audit-and-generation.md` (RFC 9309, regla del grupo propio, 22 bots de referencia, generación solo con `Disallow`, puntuación), `rendered-html-crawl.md` (HTML renderizado con Cloudflare Browser Rendering; sin probar), `title-and-description-generation.md` (tres opciones, 45 a 55 y 150 a 160 caracteres, límites por tanda, salida JSON).
- **Ampliadas:** `image-seo-and-accessibility.md` (revisión en ocho puntos, umbrales, puntuación), `internal-linking-and-conversion-paths.md` (seis frentes, mezcla de anchors, orden de prioridad, puntuación), `keyword-research-and-query-mapping.md` (mapa de clústeres frente al sitio, estados cubierto/parcial/hueco/canibalización, puntuación).
- **Corregido:** `ai-crawler-access-and-llms-txt.md` recomendaba un bloque `Allow: /` por cada bot de IA. Un bot con grupo propio **ignora el grupo `*`**, así que ese ejemplo lo dejaba sin los `Disallow` de rutas sensibles. Ahora se omiten los bots permitidos y se repiten las rutas sensibles en cualquier grupo propio. Añadidos Claude-SearchBot, Claude-User, Perplexity-User y DuckAssistBot (por verificar).
- **Punteros:** `on-page-metadata-and-urls.md`, `technical-seo-and-indexability.md`, `technical-audit-by-finding.md`, `editorial-quality-gates.md` y `official-source-register.md` (sección "Terceros").
- **Conflictos resueltos:** peso de imagen (la fuente admite hero hasta 200 KB; sigue vigente la decisión de Guille de ≤100 KB) y rangos de title/metadescripción (se distingue rango de **auditoría** de rango de **redacción**; manda la regla del cliente).
- **No incluido por diseño:** los scripts de la fuente (`onpage_metrics.py`, `image_metrics.py`, `cluster_keywords.py`, `seo_extract.py`) no se copiaron; la metodología sí. Candidatos a implementar si se repite su uso (ver `HANDSHAKE.md`).
- **Otro cambio incluido en el mismo aporte:** `scripts/site_seo_gate.py` ya traía cambios sin subir de una sesión anterior (una cadena de redirecciones 301 que termina en la canónica se informa como AVISO y no como FALLO); sus 16 pruebas pasan.
- **SKILL.md:** versión 1.7.0. **hosted-src/knowledge-map.json:** las cuatro referencias nuevas entran en los documentos 03 y 04 de la versión web (regenerada con `tools/build_hosted.py`).

# CAMBIOS v1.5.0 → v1.6.0 (2026-10-29)

Origen: una auditoría real (`caso-seo-sitio-servicios-01`) de un sitio de servicios técnicamente sano (rendimiento 97 a 100, schema rico, 0 enlaces rotos) que no posicionaba. El linter del proyecto pasaba con 0 fallos y 0 avisos: la causa estaba en lo que ese linter **no** comprobaba.

- **Nueva referencia `references/service-site-seo-gate.md`:** ocho causas raíz (nombre por jerga interna y no por búsqueda; varias páginas con la misma frase raíz; servicios delgados frente a artículos; falta de un caso del servicio que se vende; clusters de un solo artículo; host canónico sin 301 en `https://www`; `lang`/`hreflang` y `alt` mal tratados; medición y autoridad), triage del spam de enlaces entrantes, checklist de 10 puntos antes de publicar y lista de lo que no se hace (fusionar servicios o redirigir sin el dueño, reverificar volúmenes de pago, «arreglar» falsos positivos).
- **Nuevo script `scripts/site_seo_gate.py`** (solo biblioteca estándar, solo lectura) y **`scripts/test_site_seo_gate.py`** (16 comprobaciones, sin red externa): candidatos a canibalización por frase raíz del título, aperturas casi iguales, servicios delgados y secciones que faltan, `lang`/`hreflang` inconsistentes, imágenes sin atributo `alt` (distingue `alt=""` correcto de un logo sin etiqueta), menú y pie sin listas, sitemap, y `--live` con las cuatro variantes del host. Probado contra el sitio de la auditoría: reproduce la canibalización del título entre servicios, el artículo frente al servicio y el `https://www` que responde 200.
- **SKILL.md:** versión 1.6.0; principios 23 a 27 (nombrar por la búsqueda; una frase raíz y una intención por URL; estructura mínima y un caso propio por servicio; host canónico en el servidor; probar todas las rutas de acceso antes de decir «no hay datos», no inferir indexación con `site:`, y cambios de título con fecha y línea base); modo `gate`; la puerta se ejecuta en el control de calidad (paso 8) de los sitios de servicios.
- **hosted-src/knowledge-map.json:** la referencia nueva entra en el documento técnico de la versión web (regenerada con `tools/build_hosted.py`).

# Correcciones v1.5.0 (2026-10-23)

- `SKILL.md`: descripción ≤1024 caracteres; rutas de skills externas explícitas.
- `keyword-research-ia-local-desktop.md`: retirada referencia a archivo inexistente.
- `INVESTIGACION-CLICKUP-SEO.md`, `sheets-workbook-templates.md`, `HANDOFF.md`: hallazgos de seguridad en forma genérica.

# CAMBIOS v1.4.0 → v1.5.0 (2026-10-23, borrador sin publicar)

- **Nuevas referencias [ClickUp 2]:** `contract-phases-and-scope-control.md` (carpeta de contrato de 5 listas, campos de alcance, reglas de conteo y bolsa, tarea madre de landing con 9 subtareas, matriz de solicitudes, convergencia entre cuentas, higiene de tareas), `launch-checklist-new-site.md` (checklist de 12 secciones para React/SPA, plan de medición, MVP estático, auditoría en stage), `ecommerce-seo-multicountry.md` (hallazgos de Shopify, arquitectura multipaís, programático de e-commerce, plan de rendimiento y seguridad de 20 tareas), `education-program-seo.md` (programa como unidad, ficha de acción, schema de programa, gate de QA, rediseño), `measurement-traps-and-diagnosis.md` (page frente a query, distribución del enlazado, diagnóstico de caídas, priorización, regla de bloqueo; origen Obsidian).
- **Ampliadas (sección `[ClickUp 2]` al final):** clickup-task-operating-model, agency-operating-methodology, deindexing-procedure, technical-audit-by-finding (criterio de hecho por tipo), migration-redirects-and-validation (secuencia de 15 pasos, 404 en 301/410), on-page-metadata-and-urls (regla por cliente 58/140, sobre-optimización), editorial-quality-gates §11, image-seo-and-accessibility, analytics-search-console-and-decisions, keyword-research-cadence-and-triggers, programmatic-and-local-seo (publicación escalonada, GBP), internal-linking-and-conversion-paths, growth-driven-design-gdd, onboarding-and-initial-audit, technical-seo-and-indexability, editorial-pattern-long-form, entity-presence-and-knowledge-graph, wordpress-technical-audit-checklist (trampas de Elementor Pro).
- **SKILL.md:** versión 1.5.0, principios 21 (medir, no estimar) y 22 (criterio de hecho; no inflar horas), índice con las cinco referencias nuevas.
- **hosted-src/knowledge-map.json:** añade las cinco referencias nuevas.
- **Fuera del repo:** `seo-plantillas-proyecto/AGENTS.md` con el ruteo de la v1.5.0 y reglas 5-7.
- **[Sheets 2] / [Drive 2]:** `references/sheets-workbook-templates.md` §10 (libros de SEO programático, auditoría con clasificación por impacto, matriz de insumos, KWR de prospecto, oferta académica, linkbuilding / enlazado / competencia, plan editorial de autoridad, e-commerce multiidioma, operación recurrente, re-auditoría) y `references/drive-deliverables-and-guidelines.md` §12 (convenciones de entrega).
- **Plantillas nuevas en `assets/templates/` (16):** `gdd-task-brief.md`, `client-content-review-checklist.md`, `pre-launch-audit-checklist.md`, `landing-technical-sheet.md` y los CSV `gdd-time-estimates`, `programmatic-landing-inventory`, `programmatic-input-matrix`, `program-approval-matrix`, `program-data-sheet`, `product-input-matrix`, `consolidation-canonical-redirect`, `internal-linking-matrix`, `competitor-matrix`, `client-intake-matrix`, `monthly-request-log`, `ad-copy-by-angle`. Listadas en `SKILL.md`.
- **docs/INVESTIGACION-CLICKUP-SEO.md:** §23 (segunda pasada y sus límites).
- **Límites:** cobertura de ClickUp parcial por el tope diario del conector (listas pendientes registradas fuera del repo); los agentes de Drive/Sheets se detuvieron antes de cerrar y su material se integró desde notas de estructura; lo derivado solo de títulos de tarea está marcado como tal. Ver HANDOFF.

# CAMBIOS v1.3.0 → v1.4.0 (2026-10-23)

- **SKILL.md:** versión 1.4.0; paso 2 «investigar antes de preguntar»; principios 18-20; paso 8 con higiene de archivos y YMYL; enlace corregido a `docs/CAMBIOS.md`.
- **references/editorial-quality-gates.md:** secciones 8 (higiene de archivos y retiro de datos), 9 (roadmap) y 10 (YMYL).
- **references/schema-markup-for-ai-citation.md:** productos y software sin precio; plugins SEO que ya generan el grafo (Rank Math, ajustes globales); errores frecuentes ampliados.
- **references/structured-data-and-search-features.md:** validación sin marcadores, sin `Offer` vacío y sin nodos duplicados.
- **references/technical-audit-by-finding.md:** riesgo y ámbito (ajuste global de schema nunca Bajo); entrega completa con un brief por hallazgo.
- **assets/templates/task-brief.md:** riesgo/ámbito, reversión y verificación.
- **assets/templates/audit-findings-matrix.csv:** columnas Riesgo, Ámbito, Criterio de hecho, Reversión y Brief (link) al final (las fórmulas existentes no cambian).
- **assets/templates/technical-seo-guidelines.md** y **references/drive-deliverables-and-guidelines.md:** salvedades de Rank Math y de productos sin precio.
- **assets/system-manifest.json:** 1.4.0. HANDOFF y HANDSHAKE con entrada fechada.

# CAMBIOS v1.2.0 → v1.3.0 (borrador para revisión)

`seo-content-system-v2/` es una **copia completa y funcional**: el original entero, con 76 archivos, más las mejoras. No es un overlay. El original no se modificó.

## Modificado
- **SKILL.md.** Solo hay añadidos, marcados **[ClickUp]** o **[Obsidian]**; no se borró ninguna línea del original.
  - Cabecera de versión 1.3.0.
  - Principios 14–17: aprobación escrita antes de tocar el sitio en vivo, cada hallazgo como unidad de trabajo, ganancias tempranas primero, y KPI como parámetros de gestión con control de alcance.
  - Paso 0: situar la tarea en la fase del servicio y en GDD.
  - Modos nuevos: `onboarding`, `audit`, `migration`, `deindex` y `report`.
  - Paso 7: informe antes/después y dashboard de tres secciones.
  - Paso 8: revisión de compliance y de landings.
  - Paso 9 nuevo: entregar como tarea.
  - Sección de link building PR, local y programático.
  - Índice "Operación de agencia" dentro de las referencias.
  - Bloque [Obsidian] sobre la estructura de la bóveda, la nota puente con diseño y la jerarquía de evidencia.
- **`assets/system-manifest.json`** y **HANDSHAKE.md:** versión 1.3.0.
- **`references/technical-seo-lineamientos-generales.md`:** el tope de peso de imagen queda unificado en **≤ 100 KB**. Antes decía "100–150 KB" y "<150KB", lo que chocaba con la auditoría por hallazgo de ClickUp y con la decisión del HANDOFF de 100 KB por variante.
- **`references/keyword-research-ia-local-desktop.md`** y **`-web-hosted.md`:** se corrigieron 4 enlaces que estaban rotos en el original, porque apuntaban a `references/...` desde dentro de `references/`.
- **`references/agency-operating-methodology.md`** y **`technical-audit-by-finding.md`:** se actualizaron los recuentos y se añadieron referencias cruzadas.
- **`hosted-src/knowledge-map.json`:** se añadieron las 9 fuentes nuevas para que `build_hosted.py` las incluya.

## Nuevo [ClickUp]
- `references/onboarding-and-initial-audit.md`: kickoff, auditoría en 3 pasos, matriz de entendimiento, 4 tipos de KWR, competidores en 7 pasos y OKR.
- `references/growth-driven-design-gdd.md`: Estrategia → Launchpad (PAI) → Mejoras continuas (PMI/PBI), con el dashboard.
- `references/clickup-task-operating-model.md`: tarea madre y subtareas, estados, campos, niveles de servicio, alcance, 11 frentes mensuales y patrones recurrentes.
- `references/migration-redirects-and-validation.md`: comparación desarrollo/producción, plan de redirecciones, post-migración, mapa de 404 y validación de implementaciones.
- `references/wordpress-technical-audit-checklist.md`: 12 bloques.
- `references/technical-audit-by-finding.md` y `references/deindexing-procedure.md` (ya estaban en el borrador 1.3, ahora integradas).
- `assets/templates/audit-understanding-matrix.md` (nueva), además de `task-brief.md` y `seo-report.md`.

## Plantillas de proyecto
- `plantillas/AGENTS.md`: la tabla de ruteo apunta a references y templates reales de la v1.3.0, con 19 filas y todas las rutas validadas.

## Validación
- Todos los enlaces y rutas `references/`, `assets/` y `scripts/` de SKILL.md y de las references existen.
- Quedan sin resolver, por diseño, las rutas que viven fuera de la skill: `../../shared/protocolo-skill.md` del repo, y `references/06-seo-en-ghl-ai-studio.md` y `scripts/web_probe.py`, que pertenecen a las skills externas `web-go-high-level-ia` y `rea-reverse-engineer`.
- Los JSON son válidos y `editorial_lint.py --help` responde.
- Revisión de privacidad sin coincidencias en los archivos nuevos: sin clientes, dominios ni personas.

## Pendiente antes de publicar en gui-skills
- Revisión de Guille.
- `tools/build_hosted.py` para regenerar la versión hosted.
- `log_job` / `publish_job`.

## Nuevo [Drive]
Fuente: Docs, Slides y .xlsx del Drive del equipo, leídos en solo lectura el 2026-10-23. Solo se tomó estructura y metodología.
- `references/drive-deliverables-and-guidelines.md` (nuevo): informe mensual GSC+GA4, variante post-migración, acta de auditoría, memoria de sprint, lineamientos técnicos (7 bloques + checklist), propuesta de FAQs, propuesta técnica comercial (desindexación de PDFs), guía de entrevista a experto con 5 salidas, gameplan E-E-A-T trimestral (con las listas de validación reales), KWR por programa, libro de estrategia de cuenta y auditoría de GBP.
- Plantillas nuevas en `assets/templates/`: `seo-performance-report-deck.md`, `audit-review-minutes.md`, `sprint-meeting-memo.md`, `technical-seo-guidelines.md`, `faq-optimization-proposal.md`, `technical-proposal-deck.md`, `sme-interview-guide.md`, `eeat-gameplan.csv`, `kwr-program-clusters.csv`, `gbp-audit.csv`.
- Marcas [Drive] en `SKILL.md` (leyenda y bloque de plantillas) y en `deindexing-procedure`, `technical-seo-lineamientos-generales`, `analytics-search-console-and-decisions`, `keyword-research-and-query-mapping`, `editorial-pattern-long-form` y `programmatic-and-local-seo`. `knowledge-map.json` añade la nueva referencia.

## Nuevo [Sheets]
Todo se reconstruyó de 18 hojas reales, solo con la estructura.
- `references/sheets-workbook-templates.md`: libros de auditoría, migración, 404, KWR, arquitectura, plan, insumos, enlazado y seguimiento por carpeta, con vocabularios y fórmulas.
- 13 plantillas CSV en `assets/templates/`:
  - auditoría: `audit-findings-matrix`, `audit-finding-tab`;
  - migración: `migration-checklist`, `redirect-map`, `404-triage`;
  - contenido: `keyword-content-calendar`, `keyword-research-terms`, `content-architecture-map`;
  - gestión: `seo-work-plan`, `pending-tracker`, `implementation-tracker`, `traffic-opportunity-model`.
- Secciones [Sheets] añadidas en `SKILL.md`, `technical-audit-by-finding.md`, `migration-redirects-and-validation.md`, `onboarding-and-initial-audit.md` y `keyword-research-and-query-mapping.md`.
- `hosted-src/knowledge-map.json` ahora incluye la nueva referencia.
