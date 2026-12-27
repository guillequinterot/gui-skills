---
tags:
  - seo
---

# Ciclo SEO: de la exploración a la estrategia y al mantenimiento

Une lo que se investiga con lo que se planifica y se revisa. La exploración está en [keyword-research-exploration.md](keyword-research-exploration.md), la cadencia y los disparadores en [keyword-research-cadence-and-triggers.md](keyword-research-cadence-and-triggers.md) y los OKR y el roadmap iniciales en [onboarding-and-initial-audit.md](onboarding-and-initial-audit.md).

**La skill no se ejecuta sola.** Cada revisión empieza cuando alguien la pide. Al cerrar una, ofrecer un recordatorio programado (evento de calendario o tarea programada de la plataforma que se use) con la próxima fecha y la frase para pedirla; se crea solo si el dueño lo pide. `scripts/scheduler.py` no sirve para esto: solo programa el recopilador de novedades.

```text
exploración → decisión del dueño → comprobación → URL y mapa → OKR, roadmap y calendario
  → revisión mensual → revisión a fondo → siguiente exploración, sin repetir lo visto
```

## 1. De la exploración a la estrategia

| Grupo de la exploración | Qué pasa | Estado |
|---|---|---|
| **Atacar pronto** | Va a la decisión del dueño; aprobado, pasa los pasos 2 a 5 | `pendiente de decisión` → `aprobado` |
| **Probar** | No es un compromiso: con el sí del dueño y los pasos 2 y 3, una pieza de alcance controlado, con hipótesis, métrica y fecha de revisión ([experimentos](analytics-search-console-and-decisions.md#experimentos)). Con el resultado se aprueba o se descarta. **[Propuesta]** no abrir más pruebas de las que se puedan medir | `pendiente de decisión` → `en prueba` |
| **Descartar por ahora** | No entra. Se anota la razón y qué haría reabrirlo | `descartado` |

**1. Decisión del dueño.** Antes de entrar al mapa, a los OKR, al roadmap o al calendario, el dueño aprueba cada tema. Se le muestra: tema, quién lo busca, evidencia, pieza, esfuerzo, qué tiene que aportar y si exige **un servicio o un sector nuevo**. Sin respuesta queda `pendiente de decisión` y no entra. Aprobar el tema no basta para publicar un servicio: la página exige estructura mínima y un caso propio ([puerta de servicios](service-site-seo-gate.md)).

**2. Comprobar antes de comprometer.**

- **Volumen:** sin fuente se escribe «sin dato». No es cero ni motivo de descarte, pero ninguna meta, proyección ni prioridad puede apoyarse en él.
- **SERP:** leerla desde el país, con motor y localización verificados, y dar el veredicto ([keyword-research-serp-and-competitors.md](keyword-research-serp-and-competitors.md)). Sin eso el tema no pasa de `quiza`: puede figurar en el plan como tarea de validación, no como página con fecha ni como resultado de un OKR.

**3. Qué URL lo atiende.** Cruzar con el inventario (sitemap y Search Console por página y consulta):

- Una URL ya responde esa intención → **actualizarla**, no crear otra.
- Dos URLs compiten → decidir si se fusionan o se diferencian antes de escribir: una frase raíz y una intención por URL.
- Ninguna la cubre → slug nuevo; una o dos páginas según las URLs comunes de la SERP.
- No cambiar una URL publicada sin evaluar redirección, enlaces, sitemap y canonical.

**4. Mapa temático.** Asignar el clúster, pasar los filtros de alcance y las cuatro dimensiones y definir sus enlaces internos ([topical-map-and-content-architecture.md](topical-map-and-content-architecture.md)). Si no encaja en ningún clúster, probablemente no pertenece al mapa.

**5. OKR, roadmap y calendario.**

- **OKR:** el tema sirve a un objetivo de negocio y su resultado es medible, con fecha. Una página nueva no tiene línea base: primero se mide que esté publicada e indexada, y después sus datos. Los KPI son parámetros de gestión, no garantías.
- **Roadmap** del trimestre: Ahora, Después, Prueba, No hacer ([modelo de priorización](measurement-traps-and-diagnosis.md#modelo-de-priorización)); antes actualizar lo que existe que crear.
- **Calendario:** `assets/templates/keyword-content-calendar.csv`; fechas y responsables en `assets/templates/seo-work-plan.csv`; cada tarea con [task-brief.md](../assets/templates/task-brief.md).

### Lista de temas vistos

Vive en la carpeta del proyecto, nunca en la skill: `temas-vistos.csv`, desde `assets/templates/keyword-temas-vistos.csv` (`keyword,motivo,tema,estado,fecha,reabrir_si`). Entran los temas de los tres grupos, una fila por keyword y **siempre con motivo**; `estado` se actualiza cuando cambia.

La siguiente exploración la pasa a `kwr_limpiar.py --descartes`. El script solo reconoce la misma frase: las variantes se revisan a juicio. Cuando se cumpla `reabrir_si`, se quitan sus filas y se anota por qué. Sin scripts, el dueño adjunta el CSV y se compara a mano.

## 2. Ciclo de mantenimiento

| Cada cuánto | Qué se mira | Con qué | Qué se decide | Qué se entrega | Cuánto tarda |
|---|---|---|---|---|---|
| **Mensual** (revisión corta) | Search Console contra el periodo anterior, consultas nuevas, caídas, oportunidades, 14 y 28 días, errores técnicos | `scripts/gsc_solo_lectura.mjs` o exportación; indexación y rastreo | qué actualizar, escribir, corregir o no tocar | informe de una página y registro | no consta |
| **Cada 3 meses** (revisión a fondo) | el trimestre; SERP prioritarias; exploración sin lo visto, competidores y mapa según la tabla por tipo de sitio (ver «Encaje» más abajo) | exploración, SERP y mapa temático | qué entra, sale o se reintenta; OKR y roadmap siguientes | OKR y roadmap; resumen de exploración, mapa y lista de vistos cuando toque según la tabla | total: no consta. Partes, como orden de magnitud: KWR 2,5-3 h y competidores 0,5-3 h ([estimaciones](agency-operating-methodology.md#estimaciones-orden-de-magnitud-no-compromiso)) |
| **Fuera de calendario** | lo que activó el [disparador](keyword-research-cadence-and-triggers.md#disparadores-que-fuerzan-una-revisión-fuera-de-calendario) | según el caso | alcance [focalizado](keyword-research-cadence-and-triggers.md#cómo-decidir-el-alcance-de-cada-revisión) | nota en el registro | no consta |

### Revisión mensual

1. **Periodos** de la misma duración (el mes cerrado contra el anterior) y, si hay datos, contra el mismo mes del año anterior.
2. **Exportar** los dos periodos con `--dimensiones page` (caídas) y con `--dimensiones query,page` (consultas y oportunidades). El script exporta, no compara. No mezclar totales de página y de consulta: Google anonimiza parte ([trampas de medición](measurement-traps-and-diagnosis.md#trampas-de-search-console-y-medición)). «Consulta nueva» es la que no salía en la exportación anterior; no prueba que antes no se buscara.
3. **Caídas:** seguir el [orden de diagnóstico](measurement-traps-and-diagnosis.md#diagnóstico-de-caídas) antes de culpar a una actualización.
4. **Oportunidades:** posición 5-20 y muchas impresiones con CTR bajo. Antes de ampliar una página, comprobar que no compite con otra.
5. **14 y 28 días:** artículos y cambios que cumplieron esa edad desde la última revisión, contra su línea base. Es una lectura temprana: la indexación puede tardar de 2 a 3 meses. Si salieron a redes, recoger de `social-content-system` las preguntas repetidas y las correcciones.
6. **Errores técnicos:** indexación, sitemap y 404 o 5xx (Search Console o rastreo; el extractor no los trae); `site_seo_gate.py --live` y `check_schema_single_block.py` sobre lo publicado.

Informe de una página (para entregar antes y después al cliente, [seo-report.md](../assets/templates/seo-report.md)):

```text
Proyecto · periodo · comparado con · país · fuente
1. Qué cambió (clics, impresiones, CTR, posición)
2. Qué cae y causa probable (marcada como hipótesis)
3. Consultas nuevas y oportunidades (URL · consulta · posición · CTR)
4. Artículos y cambios con 14 o 28 días
5. Errores técnicos
6. Decisiones: actualizar · escribir · corregir · no tocar (responsable y fecha)
7. Próxima revisión
```

### Revisión a fondo, cada 3 meses

1. Leer el trimestre y lo decidido en las revisiones mensuales.
2. Cerrar o prorrogar lo que está `en prueba` y volver a preguntar lo `pendiente de decisión`.
3. [Exploración de descubrimiento](keyword-research-exploration.md), excluyendo la lista de vistos.
4. SERP de las prioritarias (las nuevas y las del roadmap con captura vieja) y competidores.
5. Revisar el mapa temático.
6. Contrastar los OKR y fijar OKR y roadmap del trimestre siguiente, pasando lo nuevo por la sección 1.

**Encaje con la [tabla por tipo de sitio](keyword-research-cadence-and-triggers.md#cadencia-orientativa-por-tipo-de-sitio) [Propuesta]:** la cita trimestral se mantiene para todos (pasos 1, 2 y 6, y del 4 la SERP de las prioritarias). La exploración, los competidores y el mapa (pasos 3, 4 y 5) siguen la columna «Revisión de mapa»: un sitio de 6 meses los hace un trimestre sí y otro no, y la tabla no cambia.

### Sitios pequeños o con poco tráfico

- **Cada mes** se revisa que nada se haya roto: indexación, errores, que el sitio responda, caídas bruscas; lo que cumple 14 o 28 días se anota sin concluir. No es minería de oportunidad.
- **Cada trimestre** (o más seguido, si la tabla por tipo de sitio pide revisiones más frecuentes) se decide con datos: qué actualizar, qué escribir y OKR; el mapa, con la frecuencia de la tabla por tipo de sitio.
- **[Propuesta]** «poco tráfico» es cuando un mes no da señal suficiente para comparar; no hay un umbral numérico.
- Una rotura o un disparador se atiende cuando aparece.

## 3. Registro del ciclo

Usar la [plantilla de registro](keyword-research-cadence-and-triggers.md#registro-de-cadencia-por-proyecto): última y próxima revisión de cada tipo, qué se decidió y decisiones pendientes. Sin registro, la siguiente revisión no tiene con qué comparar.

## Lista de revisión

- ¿El dueño aprobó cada tema que entró, sobre todo los de servicios o sectores nuevos?
- ¿Lo que tiene fecha tiene SERP verificada, y lo que no tiene volumen dice «sin dato»?
- ¿Cada tema quedó asignado a una URL, sin dos URLs para la misma intención?
- ¿La lista de vistos y el registro quedaron al día?
- ¿Se dijo la próxima fecha y se ofreció el recordatorio?
