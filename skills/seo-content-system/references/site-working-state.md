---
tags:
  - seo
  - aeo
---

# Estado de trabajo por sitio: archivos, no memoria de chat

## Índice

- Para qué sirve y cuándo se usa
- Estado de la evidencia
- Una URL de sitio basta para empezar
- Dónde vive el estado
- Disposición de archivos
- Ciclo de vida del tablero de ideas
- Ruteo de entrada a modo
- Informes de búsqueda con diferencia
- Auditorías fechadas con diferencia
- Relación con el resto de la skill
- Entorno alojado (sin sistema de archivos)
- Reglas que no se saltan
- Lista de revisión

## Para qué sirve y cuándo se usa

Cuando un sitio se trabaja más de una sesión, el estado (qué páginas se van a escribir, qué brief está listo, qué se preguntó a un asistente de IA, qué midió el último informe, qué halló la última auditoría) **vive en archivos de la carpeta del proyecto del usuario**. El chat y la memoria del modelo no son la fuente de verdad: se pierden, se contradicen y no se pueden comparar.

Este archivo define esa disposición, el ciclo de vida de cada idea de página y el ruteo de la entrada del usuario al modo correcto. Complementa el Paso 0 de memoria de la skill (HANDOFF/HANDSHAKE y `memoria/`): aquella memoria es de la **skill**; este estado es del **sitio**.

## Estado de la evidencia

Patrones operativos tomados de la ficha pública del bot `seo-aeo-desk` del Grok Bot Marketplace (estado de trabajo en archivos, tablero de ideas, briefs fechados, mapa de preguntas, informes y auditorías con diferencia, ruteo por tipo de entrada, una URL de sitio basta para empezar) y de la ficha pública del bot `site-audit` (auditorías fechadas y diferencia periódica). Consultado el 2026-12-24. Las fichas públicas describen el trabajo y los archivos; **no publican el texto interno de cada playbook**. Aquí se reformula el patrón con palabras propias y se encaja en la metodología ya vigente de esta skill (1.5.0 a 1.8.0). No se copian textos de esas fichas.

## Una URL de sitio basta para empezar

Si el usuario entrega solo la URL de producción del sitio, se puede arrancar: se lee el sitio público (home, servicios, blog, legales, sitemap, robots, `llms.txt` si existe) y se crea la carpeta de estado. Lo que no se sepa (qué vende, audiencia, competidores, fuente de keywords) se pregunta **después** de haber leído el sitio, en una sola lista, o se deja como supuesto etiquetado. No se inventa un sitio ni una URL de producción: si no hay URL, se pide.

## Dónde vive el estado

Los archivos van en la carpeta del proyecto del usuario, **nunca dentro del repo gui-skills** y nunca con nombres de cliente en el repo. Marcador de ruta: `<carpeta-del-proyecto>/`.

Si el usuario ya tiene otra convención (bóveda de Obsidian, Drive, ClickUp), se respeta y se enlaza; esta disposición es el valor por defecto cuando no hay otra.

Un código de caso (`caso-<tipo>-<NN>`) nombra el trabajo en el repo. El dominio real del sitio puede aparecer en los archivos de la carpeta del proyecto del usuario; no se copia al repo.

## Disposición de archivos

```text
<carpeta-del-proyecto>/
  ideas-board.md          Tablero: una fila por idea de página. Fuente de verdad del ciclo de vida.
  question-map.md         Mapa de preguntas a asistentes de IA y huecos citables del sitio.
  briefs/
    AAAA-MM-DD-<slug>.md  Brief listo para el redactor. Un archivo por brief, fechado.
  reports/
    AAAA-MM-DD-busqueda.md  Informe de búsqueda. Cada informe nuevo compara con el último guardado.
  audits/
    AAAA-MM-DD-sitio.md     Auditoría de 6 pilares del sitio. Cada reauditoría compara con la anterior.
    AAAA-MM-DD-<slug>-pagina.md  Auditoría y plan de refresco de una URL.
```

Plantillas: [ideas-board.md](../assets/templates/ideas-board.md), [question-map.md](../assets/templates/question-map.md), [writer-ready-brief.md](../assets/templates/writer-ready-brief.md), [search-report.md](../assets/templates/search-report.md), [six-pillar-site-audit.md](../assets/templates/six-pillar-site-audit.md), [page-audit-refresh-plan.md](../assets/templates/page-audit-refresh-plan.md).

Reglas de archivo:

- Un archivo fechado **no se reescribe**. El siguiente informe o auditoría es un archivo nuevo que incluye la diferencia contra el anterior.
- El tablero y el mapa de preguntas **sí se actualizan** (son el estado vivo), conservando el historial de cambios de estado en la propia fila o en una nota al pie.
- El slug del nombre de archivo es corto, en minúsculas y con guiones; no lleva el dominio.

## Ciclo de vida del tablero de ideas

Cada idea de página ocupa **una fila**. El estado solo avanza en este orden:

`idea` → `en-cola` → `brief` → `publicado`

| Estado | Significa | Condición para entrar |
|---|---|---|
| `idea` | Oportunidad detectada, aún no priorizada para producir | Hay consulta, tema o hueco observado; el volumen puede ser «sin datos» |
| `en-cola` | Elegida para producir; aún no hay brief | El usuario (o el alcance acordado) la priorizó |
| `brief` | Existe un brief fechado en `briefs/` | El brief está escrito y enlazado en la fila |
| `publicado` | La URL está en vivo | Hay URL publicada comprobable; si no se pudo abrir, no se marca |

No se salta de `idea` a `publicado` sin brief, salvo que el usuario lo pida y se deje escrito. Una idea descartada se marca `descartada` con el motivo; no se borra la fila.

El tablero **no sustituye** el mapa temático ([topical-map-and-content-architecture.md](topical-map-and-content-architecture.md)) ni el calendario de keywords (`assets/templates/keyword-content-calendar.csv`): el mapa dice qué temas cubre el sitio; el tablero dice en qué punto de producción está cada idea.

## Ruteo de entrada a modo

Clasificar la entrada **antes** de producir. Si hay varias entradas, se atienden en este orden: primero el ruteo, después el flujo maestro de `SKILL.md`.

| Entrada del usuario | Qué se produce | Dónde queda | Modos de la skill |
|---|---|---|---|
| Keywords, un tema, o solo la URL del sitio; «qué deberíamos escribir» | Tablero de ideas rankeado | `ideas-board.md` | `research`, `keyword-research`, `strategy` |
| Un tema, un clúster o una URL ya elegidos; «haz el brief» | Brief listo para el redactor | `briefs/AAAA-MM-DD-<slug>.md` y la fila pasa a `brief` | `brief` (y `write` solo si piden el texto) |
| Una URL que baja, que no posiciona, o que está por salir | Auditoría de esa página y plan de refresco | `audits/AAAA-MM-DD-<slug>-pagina.md` | `audit`, `on-page`, `update` |
| «Qué pregunta la gente a la IA», AEO, citación | Mapa de preguntas a asistentes | `question-map.md` | `geo` |
| Chequeo del sitio completo, «cómo está el sitio» | Auditoría puntuada de 6 pilares | `audits/AAAA-MM-DD-sitio.md` | `audit`, `technical` |
| «Cómo van las páginas», informe de búsqueda | Informe fechado con diferencia contra el último | `reports/AAAA-MM-DD-busqueda.md` | `measure`, `report` |

Esta skill **sí redacta** cuando el modo `write` lo pide. El brief listo para el redactor es un entregable propio; no sustituye el paquete SEO ni las puertas editoriales.

## Informes de búsqueda con diferencia

Cada informe nuevo:

1. Abre el último archivo de `reports/` (el de fecha más reciente). Si no hay ninguno, lo declara: «primer informe; no hay diferencia».
2. Compara las mismas métricas, la misma propiedad y periodos equivalentes. Si cambió la fuente o el rango, lo dice y no finge una diferencia.
3. Separa **hechos** (cifras leídas), **diferencia** (sube / baja / igual / nuevo / desaparece) e **hipótesis**.
4. Si faltan Search Console, GA4 u otra fuente, trabaja con lo que hay y escribe **datos parciales**: qué se leyó y qué no.

Nunca se inventa un volumen, una posición, un clic ni una citación para rellenar la tabla. Detalle de medición: [analytics-search-console-and-decisions.md](analytics-search-console-and-decisions.md) y [measurement-traps-and-diagnosis.md](measurement-traps-and-diagnosis.md). Plantilla: [search-report.md](../assets/templates/search-report.md). El informe mensual de deck ([seo-report.md](../assets/templates/seo-report.md), [seo-performance-report-deck.md](../assets/templates/seo-performance-report-deck.md)) sigue vigente; este informe de búsqueda es el archivo de trabajo comparable entre corridas.

## Auditorías fechadas con diferencia

La auditoría de 6 pilares y la de una URL se guardan fechadas en `audits/`. La reauditoría (mensual o cuando se pida) abre la captura anterior más reciente y lista: puntuación anterior y actual, hallazgos nuevos, corregidos, que siguen abiertos y regresiones. No se compara contra un resumen recordado del chat. Procedimiento: [six-pillar-site-audit.md](six-pillar-site-audit.md).

## Relación con el resto de la skill

- El brief de `briefs/` parte de [content-brief.md](../assets/templates/content-brief.md) y, si el objetivo es citación en IA, de [ai-citation-content-brief.md](../assets/templates/ai-citation-content-brief.md). La plantilla [writer-ready-brief.md](../assets/templates/writer-ready-brief.md) junta lo que el redactor necesita para trabajar sin otra reunión.
- El mapa de preguntas alimenta el tablero: cada hueco citable puede abrir una fila `idea`.
- Una URL en `publicado` que luego baja pasa a auditoría de página; no se borra del tablero.
- Publicar, redirigir o tocar el sitio en vivo sigue exigiendo aprobación escrita (principio 14).

## Entorno alojado (sin sistema de archivos)

En Claude.ai o ChatGPT no se pueden crear estos archivos. Se pide al usuario que suba el tablero, el último informe y la última auditoría si existen; se entrega el artefacto en Markdown para que lo guarde con el mismo nombre y fecha; y se declara si se trabajó sin el archivo previo.

## Reglas que no se saltan

- El estado del sitio vive en archivos de la carpeta del proyecto, no en el chat.
- Una URL de sitio basta para crear la carpeta y el primer tablero.
- El ciclo de vida es `idea` → `en-cola` → `brief` → `publicado`.
- Todo informe y toda auditoría nuevos comparan con el último archivo guardado del mismo tipo.
- Nunca se inventa una métrica para completar una fila. Ver el principio de no fabricar en `SKILL.md` y [six-pillar-site-audit.md](six-pillar-site-audit.md).
- Nada de esto se escribe dentro del repo gui-skills.

## Lista de revisión

- ¿La carpeta de estado está en el proyecto del usuario, no en el repo?
- ¿El tablero tiene una fila por idea y el estado usa solo el ciclo definido?
- ¿El brief, el informe o la auditoría quedaron fechados?
- ¿El informe o la auditoría nuevos declaran la diferencia, o declaran que es la primera corrida?
- ¿Se dijo cuando los datos eran parciales?
