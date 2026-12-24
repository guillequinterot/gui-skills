---
tags:
  - seo
  - audit
---

# Auditoría de sitio en 6 pilares: puntuación, P0/P1/P2, evidencia y diferencia

## Índice

- Para qué sirve y cuándo se usa
- Estado de la evidencia
- Relación con las otras auditorías de la skill
- Condición de arranque
- Los seis pilares
- Cómo se puntúa
- Prioridad P0 / P1 / P2
- Evidencia por hallazgo
- Métricas de laboratorio: no se inventan
- Diferencia periódica
- Entrega
- Reglas que no se saltan
- Lista de revisión

## Para qué sirve y cuándo se usa

Cuando el usuario pide un chequeo del sitio completo («cómo está el sitio», «auditoría», «revisa la web»), se recorre **un** sitio de producción en seis pilares a la vez: **SEO, contenido, velocidad, accesibilidad, CRO y schema**. El resultado es una puntuación, una lista de hallazgos priorizados y, si ya hubo una auditoría guardada, la diferencia contra esa captura.

No sustituye el trabajo de keywords, briefs ni redacción. No implementa cambios en el sitio: entrega hallazgos y, si se piden, briefs de tarea. Tocar el sitio en vivo sigue exigiendo aprobación escrita.

## Estado de la evidencia

Patrón operativo tomado de la ficha pública del bot `site-audit` del Grok Bot Marketplace: auditoría conjunta de SEO + contenido + velocidad + accesibilidad + CRO + schema; puntuación; prioridad P0/P1/P2; URL de evidencia en cada hallazgo; diferencia mensual o periódica contra la auditoría anterior; prohibición de inventar métricas de Lighthouse, PageSpeed Insights u otro laboratorio. Consultado el 2026-12-24. La ficha pública no publica el playbook interno. Aquí se reformula el patrón y se encaja en la metodología ya vigente: [audit-scoring-and-weights.md](audit-scoring-and-weights.md) (categorías, pesos, deducción por gravedad × confianza), [technical-audit-by-finding.md](technical-audit-by-finding.md) (cada hallazgo como unidad de trabajo) y [service-site-seo-gate.md](service-site-seo-gate.md).

Los pesos de los seis pilares y las deducciones P0/P1/P2 de este archivo son **valores iniciales** para poder comparar una corrida con la siguiente. La regla del cliente manda. Ajustarlos solo con casos reales y dejando escrito el cambio.

## Relación con las otras auditorías de la skill

Tres capas, todas vigentes:

| Capa | Archivo | Qué aporta |
|---|---|---|
| Por hallazgo | [technical-audit-by-finding.md](technical-audit-by-finding.md) | Cada hallazgo es una tarea con origen, URLs, criterio de hecho y responsable. Prioridad de gestión: Alta / Media / Baja |
| Puntuación SEO de 5 categorías | [audit-scoring-and-weights.md](audit-scoring-and-weights.md) | Rastreo, técnico, on-page, contenido y autoridad, con pesos 30/25/20/15/10 |
| 6 pilares de sitio | este archivo | SEO + contenido + velocidad + accesibilidad + CRO + schema, con P0/P1/P2, URL de evidencia y diferencia periódica |

Un chequeo de sitio completo ejecuta esta capa de 6 pilares **y** puede usar la puntuación de 5 categorías como detalle del pilar SEO. La matriz por hallazgo y el brief por hallazgo siguen siendo la forma de pasar el trabajo a otra persona. No se abandona ninguna de las tres.

Equivalencia orientativa (no rígida): un P0 suele ser prioridad Alta; un P1, Alta o Media; un P2, Media o Baja. Si el cliente usa otra escala, se anota la correspondencia en el informe.

## Condición de arranque

Hace falta una **URL de producción dicha por una persona**. No se inventa el sitio. No se audita un entorno de prueba como si fuera producción sin decirlo.

Una URL basta para empezar. Se lee el sitio público y se declara el tamaño de la muestra (home más 3 a 5 URLs por plantilla, o el rastreo completo si hay herramienta). Si la muestra es parcial, se escribe.

## Los seis pilares

| Pilar | Qué mira | Referencias de la skill |
|---|---|---|
| SEO | Rastreo, indexación, canonical, host canónico, titles, H1, enlazado, sitemap, robots | [technical-seo-and-indexability.md](technical-seo-and-indexability.md), [audit-scoring-and-weights.md](audit-scoring-and-weights.md), [on-page-metadata-and-urls.md](on-page-metadata-and-urls.md) |
| Contenido | Intención, páginas delgadas, E-E-A-T, frescura, canibalización, huecos frente a la demanda | [service-site-seo-gate.md](service-site-seo-gate.md), [editorial-quality-gates.md](editorial-quality-gates.md) |
| Velocidad | Core Web Vitals, Lighthouse o PageSpeed Insights **solo si se midieron**; peso de imagen, CSS/JS que bloquean | [measurement-traps-and-diagnosis.md](measurement-traps-and-diagnosis.md), [technical-seo-lineamientos-generales.md](technical-seo-lineamientos-generales.md) |
| Accesibilidad | `alt`, contraste comprobable, encabezados, etiquetas de formulario, idioma de la página | [image-seo-and-accessibility.md](image-seo-and-accessibility.md) |
| CRO | CTA, fricción, formularios, siguiente paso, coherencia oferta–página | [conversion-and-content-performance.md](conversion-and-content-performance.md), [internal-linking-and-conversion-paths.md](internal-linking-and-conversion-paths.md) |
| Schema | Un solo bloque JSON-LD con `@graph`, tipos coherentes con lo visible, sin marcadores | [schema-markup-for-ai-citation.md](schema-markup-for-ai-citation.md), [structured-data-and-search-features.md](structured-data-and-search-features.md) |

Esta auditoría **no certifica** cumplimiento legal de accesibilidad ni sustituye una revisión WCAG completa. Declara lo observado.

## Cómo se puntúa

1. Cada pilar empieza en 100.
2. Cada hallazgo resta según su prioridad, multiplicado por la confianza (alta ×1, media ×0,5, baja ×0,25), igual que en [audit-scoring-and-weights.md](audit-scoring-and-weights.md):

| Prioridad | Deducción inicial |
|---|---|
| P0 | 15 a 30 |
| P1 | 8 a 12 |
| P2 | 1 a 6 |

3. Un pilar que **no se pudo medir** (por ejemplo velocidad sin PageSpeed ni datos de campo) queda **«no evaluado»**. No se le pone un número. Su peso se reparte entre los pilares sí evaluados y se dice en el resumen.
4. La puntuación global es la media de los pilares evaluados, salvo que el cliente fije pesos. Se declara la fórmula usada.
5. Un P0 abierto se nombra siempre en el resumen, aunque la nota sea alta.
6. Bandas (las mismas de la auditoría de 5 categorías): 90 o más, excelente · 75 a 89, buena · 60 a 74, mejorable · 40 a 59, deficiente · menos de 40, crítica.

La puntuación comunica el estado de **esta** revisión con **esta** evidencia. No es una nota de Google.

## Prioridad P0 / P1 / P2

| Prioridad | Entra aquí |
|---|---|
| P0 | Impide rastrear, indexar, usar o convertir; riesgo legal o de seguridad visible; schema o host canónico rotos en plantilla; formulario de conversión que no envía |
| P1 | Impacto alto con esfuerzo razonable en este ciclo: titles duplicados en plantilla, LCP medido fuera de umbral, CTA ausente en páginas de decisión, JSON-LD inválido |
| P2 | Mejora real de menor urgencia: alt incompleto en imágenes no críticas, schema recomendable pero no bloqueante, fricción menor de CRO |

Cada hallazgo lleva también impacto y esfuerzo (alto, medio, bajo), como en la auditoría por hallazgo.

## Evidencia por hallazgo

Cada hallazgo lleva:

1. Identificador estable (`SEO-01`, `VEL-02`…) para poder seguirlo en la diferencia.
2. Pilar y prioridad P0 / P1 / P2.
3. Título de una frase.
4. **URL de evidencia** (la página donde se ve) más el dato observado. Si no hay URL única (ajuste global), se listan las URLs de muestra.
5. Por qué importa.
6. Recomendación accionable.
7. Estado de medición: medido / observado en HTML / no evaluado.

Si no se pudo comprobar, el hallazgo no se afirma: se escribe «no evaluado» o «candidato» y qué faltó.

## Métricas de laboratorio: no se inventan

Nunca se inventa una puntuación de Lighthouse, un resultado de PageSpeed Insights, un LCP, INP, CLS, TTFB ni ningún otro dato de laboratorio o de campo. Si la herramienta no corrió, devolvió cuota agotada o no hay clave, el pilar Velocidad queda **no evaluado** y se dice. PageSpeed: una sola pasada no es concluyente; mínimo tres por URL cuando sí se mide ([measurement-traps-and-diagnosis.md](measurement-traps-and-diagnosis.md)).

La misma prohibición cubre volumen de búsqueda, dificultad, posición, clics y citaciones en IA: si no hay fuente, «sin datos».

## Diferencia periódica

La reauditoría (mensual por defecto, o cuando el usuario la pida) abre el archivo más reciente de `audits/` del mismo sitio y produce un archivo nuevo. La diferencia compara **archivos**, no el recuerdo del chat.

La sección de diferencia lista:

- Puntuación global y por pilar: anterior, actual, delta. Un pilar que pasa de «no evaluado» a medido (o al revés) se marca **no comparable**.
- Hallazgos **nuevos**.
- Hallazgos **corregidos** (estaban abiertos y ya no se observan, con la URL re-comprobada).
- Hallazgos que **siguen abiertos**.
- **Regresiones** (algo que estaba bien y ahora falla).
- Cambios de muestra, herramienta o pesos, si los hubo.

Si no hay auditoría anterior, se declara «primera captura; no hay diferencia».

## Entrega

Archivo: `<carpeta-del-proyecto>/audits/AAAA-MM-DD-sitio.md`, desde la plantilla [six-pillar-site-audit.md](../assets/templates/six-pillar-site-audit.md).

Además, cuando el trabajo pase a otra persona: matriz de hallazgos y un brief por hallazgo, como pide [technical-audit-by-finding.md](technical-audit-by-finding.md).

## Reglas que no se saltan

- Una URL de producción dicha por una persona; nunca inventar el sitio.
- Seis pilares; el que no se midió queda «no evaluado».
- Todo hallazgo lleva P0/P1/P2 y URL de evidencia, o la nota de que no se pudo medir.
- Nunca inventar métricas de laboratorio ni de búsqueda.
- Toda reauditoría compara con el archivo anterior guardado.
- No tocar el sitio en vivo sin aprobación escrita.
- No presentar esta auditoría como certificación de accesibilidad.

## Lista de revisión

- ¿Hay URL de producción y se dijo el tamaño de la muestra?
- ¿Los seis pilares están puntuados o marcados «no evaluado»?
- ¿Cada hallazgo tiene prioridad, URL y dato observado?
- ¿Alguna cifra de Lighthouse, PSI o Core Web Vitals carece de fuente?
- ¿Hay P0 abierto fuera del resumen?
- ¿La diferencia cita el archivo anterior, o declara que es la primera captura?
