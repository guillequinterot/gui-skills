---
tags:
  - seo
  - geo
  - aeo
---

# Mapa de preguntas a asistentes de IA

## Índice

- Para qué sirve y cuándo se usa
- Estado de la evidencia
- Qué es un hueco citable
- Cómo se construye
- Relación con el tablero y con GEO
- No fabricar citaciones
- Lista de revisión

## Para qué sirve y cuándo se usa

Cuando el usuario pregunta qué consulta la gente a ChatGPT, Copilot, Perplexity, Gemini u otro asistente en su nicho, y **dónde el sitio no ofrece nada que un asistente pueda citar**. El entregable es `question-map.md` en la carpeta de estado del sitio ([site-working-state.md](site-working-state.md)).

No sustituye el playbook de citación ([ai-citation-and-geo-playbook.md](ai-citation-and-geo-playbook.md)) ni el brief GEO ([ai-citation-content-brief.md](../assets/templates/ai-citation-content-brief.md)): el mapa dice **qué falta**; aquellos dicen **cómo** hacer una pieza citable.

## Estado de la evidencia

Patrón operativo tomado de la ficha pública del bot `seo-aeo-desk` del Grok Bot Marketplace (mapa de preguntas: lo que la gente pregunta a asistentes de IA y dónde el sitio no da nada citable). Consultado el 2026-12-24. Reformulado; no se copia el playbook interno, que no es público.

## Qué es un hueco citable

Una pregunta es un **hueco** cuando, con la evidencia reunida:

- se observó que se formula (consulta en Search Console, autocompletado, People Also Ask, pregunta real a un asistente, comunidad, brief del usuario), **y**
- el sitio no tiene una URL que responda de forma directa, verificable y enlazable, **o** la tiene pero el fragmento no es citable (respuesta enterrada, sin dato, sin autor, detrás de un muro, o contradicha por otra URL).

Si no se pudo observar la pregunta en ninguna fuente, se anota como **hipótesis**, no como demanda.

## Cómo se construye

1. Partir del sitio (una URL basta) y de lo que el usuario ya sepa del nicho.
2. Reunir preguntas desde las fuentes **disponibles y comprobadas**. Declarar cuáles se usaron y cuáles no.
3. Por cada pregunta: texto de la pregunta, fuente y fecha, URL del sitio que hoy responde (o «nada citable»), calidad de esa respuesta, hueco sí/no, idea asociada en el tablero.
4. No afirmar que un asistente «cita» o «no cita» el sitio salvo haberlo observado en esa sesión o tener un informe aportado por el usuario. Sin esa observación: «citación no observada».
5. Los huecos priorizados pueden abrir filas `idea` en el tablero.

Plantilla: [question-map.md](../assets/templates/question-map.md).

## Relación con el tablero y con GEO

- El mapa vive junto al tablero; no lo reemplaza.
- Una pregunta con hueco y con intención de página propia pasa a `idea`.
- Si varias preguntas se resuelven con un agrupador, una sola fila de tablero, como indica el playbook de citación.
- Distinguir siempre recuperación (lo que el asistente puede leer hoy) de entrenamiento.

## No fabricar citaciones

Nunca se inventa una citación, una mención, un recuento de apariciones en IA ni un volumen de prompts. Si no hay Profound, Search Console, captura aportada o consulta hecha en esta sesión, se escribe «sin datos» o «no observado». Trabajar con datos parciales se declara al inicio del mapa.

## Lista de revisión

- ¿Cada pregunta tiene fuente y fecha, o está marcada como hipótesis?
- ¿Cada hueco dice qué URL responde hoy, o «nada citable»?
- ¿Alguna citación se afirmó sin haberla observado?
- ¿Los huecos priorizados están enlazados al tablero?
