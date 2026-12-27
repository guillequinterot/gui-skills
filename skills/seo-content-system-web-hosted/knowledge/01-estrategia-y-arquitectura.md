<!-- GENERADO por tools/build_hosted.py desde skills/seo-content-system (v1.12.1, huella 2e01f1edeb76). NO EDITAR A MANO: cambia la skill o hosted-src/ y regenera con `python tools/build_hosted.py`. -->

# Estrategia, arquitectura y keyword research

Cómo investigar demanda, construir el mapa temático del sitio, redactar briefs y diseñar enlazado interno. Consolidado a partir de varios archivos de referencia de la skill `seo-content-system` — cada sección conserva el archivo de origen para trazabilidad.

---

## Fuente original: `search-intent-and-customer-journey.md`

# Intención de búsqueda y customer journey

## Índice

- Diferencia central
- Taxonomía de intención
- Etapas del recorrido
- Método de clasificación
- Matriz de decisiones
- Consultas mixtas
- Errores frecuentes

## Diferencia central

La intención describe lo que la persona intenta resolver en la búsqueda actual. El journey representa su relación con una decisión o con la marca.

No fusionar ambos campos.

## Taxonomía de intención

- **Informativa:** aprender, comprender o resolver una duda.
- **Investigación comercial:** comparar enfoques, proveedores, características, precios o riesgos.
- **Transaccional:** comprar, contratar, reservar, registrarse o solicitar.
- **Navegacional:** llegar a una marca, producto, cuenta o página concreta.
- **Mixta:** dos intenciones tienen peso real y la página puede resolver ambas sin dispersarse.

Registrar por separado:

- Intención principal.
- Intención secundaria.
- Componente local: sí/no.
- Necesidad de actualidad: baja/media/alta.

## Etapas del recorrido

- **Atracción:** reconoce un tema, problema u oportunidad.
- **Consideración:** evalúa soluciones y criterios.
- **Decisión:** reduce riesgo y busca actuar.
- **Fidelización:** necesita soporte, adopción, renovación o ampliación.

Una consulta informativa puede pertenecer a cualquier etapa:

| Consulta | Intención | Journey |
|---|---|---|
| Qué es identidad visual | Informativa | Atracción |
| Qué incluye un servicio de identidad visual | Informativa | Consideración |
| Qué archivos debo entregar para iniciar el branding | Informativa | Decisión |
| Cómo aplicar el manual de marca | Informativa | Fidelización |

## Método de clasificación

1. Leer la formulación literal.
2. Identificar verbo, objeto, modificadores, ubicación y marca.
3. Revisar resultados actuales cuando sea posible.
4. Reconocer formatos predominantes sin copiarlos automáticamente.
5. Determinar qué respuesta cerraría satisfactoriamente la búsqueda.
6. Estimar el nivel de conocimiento.
7. Identificar la objeción que impide avanzar.
8. Seleccionar CTA y página siguiente.

## Matriz de decisiones

| Intención y etapa | Prioridad editorial | Evidencia | CTA |
|---|---|---|---|
| Informativa + atracción | Claridad y contexto | Definiciones, fuentes, ejemplos | Explorar guía relacionada |
| Comercial + consideración | Criterios y comparación | Casos, metodología, límites | Conocer servicio o caso |
| Transaccional + decisión | Alcance y reducción de riesgo | Precio, proceso, prueba, condiciones | Solicitar, reservar o comprar |
| Informativa + fidelización | Aplicación práctica | Pasos, soporte, recursos | Usar recurso o contactar soporte |

## Consultas mixtas

No etiquetar “mixta” para evitar decidir. Registrar:

```text
Intención principal:
Intención secundaria:
Porcentaje o peso aproximado:
Secciones que resuelven cada una:
CTA compatible:
```

Separar en páginas distintas cuando:

- Las audiencias son diferentes.
- Las acciones esperadas se contradicen.
- La profundidad necesaria hace que una intención quede enterrada.
- El contenido existente muestra canibalización.

## Errores frecuentes

- Asociar automáticamente “qué es” con atracción.
- Tratar toda consulta local como transaccional.
- Elegir formato solo por volumen.
- Insertar un CTA de venta agresivo en una consulta temprana.
- Copiar la SERP sin evaluar diferenciación.
- Crear una página por cada variante lingüística sin necesidad propia.

---

## Fuente original: `keyword-research-and-query-mapping.md`

# Investigación de keywords y mapeo de consultas

## Índice

- Orden de fuentes
- Campos de la matriz
- Clustering
- Priorización
- Canibalización
- Query fan-out
- Entregable

Para la planificación de arquitectura a nivel de sitio completo (antes de llegar al clustering de una sección puntual), ver [topical-map-and-content-architecture.md](01-estrategia-y-arquitectura.md). Para el flujo asistido por IA en entornos con acceso local o alojados, ver keyword-research-ia-local-desktop.md (`keyword-research-ia-local-desktop.md`, no incluido en este paquete) y [keyword-research-ia-web-hosted.md](09-keyword-research-hosted.md). Para cada cuánto repetir esta investigación, ver [keyword-research-cadence-and-triggers.md](01-estrategia-y-arquitectura.md).

## Orden de fuentes

Priorizar:

1. Consultas reales de Search Console.
2. Búsqueda interna, ventas, soporte, CRM y entrevistas.
3. Datos del sitio y contenido existente.
4. Resultados de búsqueda actuales.
5. Google Trends y herramientas de demanda.
6. Competidores y publicaciones sectoriales.
7. Foros y comunidades como evidencia de lenguaje, no como autoridad factual.

Registrar fuente y fecha. No presentar estimaciones de volumen o dificultad como datos exactos.

## Campos de la matriz

```text
Keyword principal
Consulta real
Variaciones naturales
Intención principal
Intención secundaria
Componente local
Journey
Entidad principal
Problema o pregunta
Formato sugerido
URL asignada
Prioridad comercial
Demanda
Dificultad o competencia
Riesgo de canibalización
Fuente
Fecha
Estado
```

## Clustering

Agrupar por necesidad y respuesta, no solo por coincidencia de palabras.

Dos consultas pertenecen al mismo clúster cuando:

- Esperan una respuesta sustancialmente similar.
- Comparten intención y etapa.
- Una página puede resolverlas con claridad.
- Los resultados actuales muestran solapamiento razonable.

Separarlas cuando exigen un formato, entidad, ubicación, profundidad o acción diferente.

Para decidirlo con evidencia, comparar el top 10: con muchas URL comunes (la skill usa 3 o 4) es una página; con casi ninguna, dos; en el caso intermedio **decide una persona**. Una frase más larga con la misma SERP («falsa long tail») no es más fácil ni merece URL propia. Detalle y script: [keyword-research-serp-and-competitors.md](09-keyword-research-hosted.md).

## Priorización

Usar una puntuación explicable, por ejemplo:

```text
Prioridad = valor de negocio + evidencia de demanda + ajuste estratégico
          + oportunidad orgánica - esfuerzo - riesgo
```

No convertir umbrales como KD < 40 o volumen > 100 en reglas universales. Ajustar al mercado, autoridad, ticket, margen y madurez del sitio.

Vista opcional, que no sustituye la anterior: viabilidad = competencia × visibilidad × rentabilidad (1 a 3, siendo 3 lo favorable; `assets/templates/keyword-viabilidad.csv`). Mostrar por separado el **tamaño** de la oportunidad y si es **ganable**: no son lo mismo.

## Canibalización

Investigar:

- Varias URLs reciben impresiones por la misma consulta.
- El ranking alterna entre páginas.
- Anchors internos apuntan a destinos distintos para la misma necesidad.
- Los títulos prometen lo mismo.
- Una página informativa compite con una transaccional.

Opciones:

- Diferenciar intención.
- Consolidar.
- Redirigir.
- Cambiar enlazado.
- Reorientar el contenido.
- Mantener ambas si cumplen funciones distintas y los datos lo respaldan.

## Query fan-out

Generar subpreguntas plausibles para cubrir relaciones útiles:

- Definición.
- Causas.
- Comparaciones.
- Pasos.
- Costos.
- Riesgos.
- Excepciones.
- Aplicación local o sectorial.

No afirmar que estas subpreguntas son exactamente las consultas internas de Google, ChatGPT u otro sistema.

## Entregable

Cada clúster debe terminar con:

- Página objetivo.
- Intención y journey.
- Promesa central.
- Subtemas.
- Fuentes requeridas.
- Enlaces entrantes y salientes.
- CTA.
- KPI.
- Fecha de revisión.


## Formato de hoja del equipo [Sheets]
- Calendario editorial (una fila por pieza, con la aprobación del cliente en la misma fila): `assets/templates/keyword-content-calendar.csv`.
- Términos por pieza (dificultad, volumen, CPC, CPS, objetivo SEO/IA): `assets/templates/keyword-research-terms.csv`.
- Mapeo de keywords a la arquitectura (niveles 1–4, tipología, metadatos con caracteres restantes): `assets/templates/content-architecture-map.csv`.


## KWR por programa y gameplan E-E-A-T [Drive]
Usa una pestaña por programa con bloques *Keyword · VOL/M · Dificultad* y una pestaña Resumen (`assets/templates/kwr-program-clusters.csv`). El gameplan trimestral con preguntas al experto va en `assets/templates/eeat-gameplan.csv`. Ver `references/drive-deliverables-and-guidelines.md` §7–8.



## Mapa de clústeres frente al sitio: cobertura y acción por clúster (SEO Skills, 2026-10-30)

Origen: skill `keyword-cluster` de `seo-skills.com` (Jorge Jaramillo), reformulada; el repositorio no declara licencia. Cruza una lista de keywords con las páginas existentes y deja una acción por clúster. No sirve para optimizar el title de una sola página ([title-and-description-generation.md](03-on-page-y-datos-estructurados.md)) ni para una auditoría completa ([audit-scoring-and-weights.md](04-seo-tecnico.md)).

### Qué fuente de keywords hay
- **Lista del usuario** (Search Console, Semrush, Ahrefs, Keyword Planner o manual): lo ideal, porque trae volumen y dificultad.
- **Sin lista:** construirla con términos de títulos y H1 del sitio y con ideas de un modelo de lenguaje (sinónimos, preguntas, comparaciones, términos transaccionales, variantes por público o uso).
- **Regla:** las keywords generadas por un modelo **no tienen volumen ni dificultad**. Rotularlas "generadas por IA, sin volumen", no inventar cifras y sugerir validarlas con Keyword Planner o Search Console.
- **Sin sitio o sin la keyword en el sitio** no es un error: todos los clústeres salen como "hueco" y el entregable es la arquitectura de páginas por crear.

### Agrupar y corregir
Un agrupamiento léxico automático (normalizar minúsculas, tildes, palabras vacías y plurales; fusionar por tokens contenidos o por similitud de Jaccard, umbral inicial 0,5; pilar = la de mayor volumen entre las más genéricas) **no entiende significado**. La persona corrige:

1. Fusionar sinónimos y variantes que se separaron.
2. Separar falsos amigos y clústeres con **intenciones mezcladas**: una consulta transaccional y una informativa no comparten página.
3. Confirmar la intención de cada clúster (informacional, comercial, transaccional, navegacional). Los clústeres "genéricos" son términos amplios: decidir con el contexto del negocio.
4. Pilar y apoyo: el pilar es el de mayor volumen **entre los términos más genéricos** (una frase larga con más volumen no desplaza al término amplio); el resto son subtemas o secciones. **Una página por intención, no por keyword.**
5. Si hay duda entre fusionar y separar, **separar** y anotarlo.
6. Si el usuario aporta los 10 primeros resultados por keyword, fusionar los clústeres que comparten 3 o 4 URLs o más. Sin esos datos, no simularlos.

### Acción por clúster
| Estado | Significado | Acción |
|---|---|---|
| Cubierto | Hay una página adecuada | Optimizar la existente (title, H1, secciones para términos de apoyo) |
| Parcial | Hay algo cercano | Ampliar el contenido o rehacer la página más próxima |
| Hueco | No hay página | Crear (tipo: categoría, producto, guía, comparación, landing, herramienta gratis o video, según lo que muestre la SERP; slug propuesto) |
| Canibalización | Varias páginas compiten por el pilar | Elegir una canónica, consolidar o diferenciar por intención (ver "Canibalización" arriba) |

Orden de acciones: **crear, consolidar, optimizar**, según volumen × intención × esfuerzo.

### Prioridad, solo con datos reales
Alto volumen + baja dificultad + intención alineada + posición actual entre 8 y 20 (ganancia rápida). Sin volumen ni dificultad, ordenar por intención y cobertura y decirlo.

### Puntuación (solo si hay cruce con el sitio y volumen; si no, sin nota)
| Criterio | Peso | Medida |
|---|---|---|
| Cobertura | 50 % | Parte del volumen total en clústeres cubiertos (parcial cuenta 0,5) |
| Canibalización | 25 % | 100 menos 25 por clúster con páginas que compiten (mínimo 0), ponderado por volumen |
| Alineación de intención | 25 % | Parte del volumen cuya página existente coincide con la intención del clúster (revisión manual) |

Hallazgos típicos: clúster de alto volumen sin página; página transaccional que atiende una consulta informativa; dos URLs que compiten por un pilar; clústeres de una sola keyword sin potencial (descartar o fusionar).

### Entregable y límites
- Tabla del mapa: clúster (pilar), intención, acción, URL actual o propuesta, keywords de apoyo.
- Tope de unos **50 clústeres**; el resto, "cola larga" con una nota.
- Al volver a ejecutar el agrupamiento con otros parámetros se **regeneran** los clústeres: copiar antes las correcciones manuales a la tabla del mapa.

---

## Fuente original: `keyword-research-cadence-and-triggers.md`

# Cada cuánto hacer keyword research: cadencia y disparadores

## Índice

- Principio
- Estado de la evidencia
- Tres tipos de keyword research, tres cadencias distintas
- Cadencia orientativa por tipo de sitio
- Disparadores que fuerzan una revisión fuera de calendario
- Cómo decidir el alcance de cada revisión
- Registro de cadencia por proyecto
- Errores frecuentes
- Lista de revisión

## Principio

"Hacer keyword research" no es un evento único ni una tarea de calendario fijo idéntica para todos los proyectos: la frecuencia correcta depende de qué tipo de investigación es, de la velocidad de publicación del sitio, de la volatilidad del sector y de señales concretas de rendimiento — no de un número universal de meses. Este archivo cierra ese hueco: aplica tanto en la ruta local (keyword-research-ia-local-desktop.md (`keyword-research-ia-local-desktop.md`, no incluido en este paquete)) como en la ruta alojada ([keyword-research-ia-web-hosted.md](09-keyword-research-hosted.md)).

Qué se mira y qué se decide en la revisión mensual y en la trimestral, y cómo entra al plan lo que se encuentra: [seo-strategy-and-maintenance-cycle.md](01-estrategia-y-arquitectura.md). El roadmap y los OKR de partida salen del [onboarding](01-estrategia-y-arquitectura.md). La skill no se ejecuta sola: cada revisión hay que pedirla, y se puede pedir un recordatorio programado.

## Estado de la evidencia

Los rangos de cadencia de este archivo son **heurística de consultoría razonable**, no una cifra medida ni una regla de Google. Se construyen sobre dos piezas ya presentes en la skill que sí tienen justificación propia: la recomendación de revisar el mapa temático cada 3-6 meses (`topical-map-and-content-architecture.md`) y la revisión mensual de logs/consultas ya sugerida para flujos de IA (`ai-assisted-search-console-workflow.md`, `ai-crawler-access-and-llms-txt.md`). Tratar como candidata a ajustar con evidencia propia del proyecto, no como calendario fijo.

## Tres tipos de keyword research, tres cadencias distintas

No es lo mismo investigar desde cero que dar mantenimiento a lo que ya existe. Distinguir:

### 1. Investigación fundacional (mapa temático completo)

Construir o reconstruir el mapa temático completo del sitio (`topical-map-and-content-architecture.md`): tema principal, clusters, universo de subtemas.

- **Cuándo:** al arrancar un proyecto nuevo, o cuando el negocio cambia de forma material (nueva línea de producto, nuevo mercado/país, rebranding, fusión de sitios).
- **No tiene cadencia de calendario fija** — es event-driven, no periódica. Repetirla completa sin que el negocio haya cambiado es desperdiciar el trabajo ya hecho.
- Si no se conoce la demanda, uno de sus insumos es la [exploración de descubrimiento](09-keyword-research-hosted.md).

### 2. Revisión y expansión del mapa existente

Revisar el mapa ya construido para detectar huecos nuevos, consolidar duplicados y ajustar prioridades — no reconstruirlo desde cero.

- **Cadencia orientativa:** cada 3-6 meses (ya establecida en `topical-map-and-content-architecture.md`). Sitios con publicación intensa o sectores volátiles, hacia el extremo de 3 meses; sitios estables con publicación baja, hacia 6 meses.
- Los huecos nuevos se buscan con la [exploración de descubrimiento](09-keyword-research-hosted.md), excluyendo los temas ya vistos o descartados.

### 3. Minería de keywords de oportunidad (mantenimiento continuo)

Detectar keywords de oportunidad sobre contenido ya publicado usando datos reales de Search Console (`analytics-search-console-and-decisions.md`, `ai-assisted-search-console-workflow.md`): posición 5-20, impresiones altas con CTR bajo, gaps de contenido.

- **Cadencia orientativa:** mensual para sitios con volumen alto de tráfico/páginas donde hay suficientes datos nuevos cada mes para que el análisis sea confiable; trimestral para sitios pequeños o de bajo tráfico, donde un mes no acumula señal suficiente en Search Console.
- Esta es la cadencia que más se beneficia de automatización (ver `ai-assisted-search-console-workflow.md`), precisamente porque se repite con frecuencia sobre las mismas URLs.

## Cadencia orientativa por tipo de sitio

| Tipo de sitio / sector | Revisión de mapa | Minería de oportunidad |
|---|---|---|
| Ecommerce o sector de alta competencia y cambio rápido (moda, tecnología, finanzas) | 3 meses | Mensual |
| Servicios B2B o profesionales con catálogo estable | 4-6 meses | Mensual a trimestral |
| Sitio local o de nicho con baja competencia | 6 meses | Trimestral |
| Contenido evergreen de bajo volumen de publicación | 6-12 meses | Trimestral a semestral |

Ajustar siempre con datos propios del proyecto (velocidad real de cambio de la SERP, volumen de tráfico, capacidad del equipo) en vez de aplicar la tabla de forma mecánica.

## Disparadores que fuerzan una revisión fuera de calendario

Cualquiera de estos eventos justifica adelantar la revisión sin esperar al ciclo programado:

- **Core update o spam update de Google** confirmado (ver cadencia "por evento" ya establecida en `update-governance-and-research.md`).
- **Caída o subida sostenida** de impresiones, clics o posición media en un clúster completo, no solo una URL.
- **Aparición de una nueva feature de SERP** relevante para el sector (por ejemplo, AI Overviews empieza a aparecer en consultas transaccionales del nicho).
- **Un competidor gana visibilidad** notable en el mismo campo temático.
- **Lanzamiento de un producto, servicio o línea de negocio nueva.**
- **Canibalización detectada** entre dos o más URLs propias.
- **Cambio de plataforma, CMS o migración** que pueda haber alterado arquitectura o URLs.
- **Anomalía puntual** en Search Console (caída repentina de una página que antes tenía tráfico estable).

## Cómo decidir el alcance de cada revisión

No cada disparador exige repetir la investigación fundacional completa:

```text
¿Cambió el negocio (producto, mercado, marca)?      → investigación fundacional
¿Cambió el algoritmo o la SERP de forma amplia?      → revisión del mapa + validación SERP de clusters afectados
¿Hay una anomalía en una URL o clúster puntual?      → minería de oportunidad focalizada en esa URL/clúster
¿Pasó el tiempo del ciclo normal sin eventos?        → revisión de mapa según la cadencia de la tabla
¿Se buscan temas que todavía no se conocen?          → exploración de descubrimiento, sin lo ya visto
```

## Registro de cadencia por proyecto

Guardar en la nota del proyecto del usuario (en Obsidian, si lo usa) o en `00_PROYECTO` de la matriz:

```text
Proyecto:
Cadencia de revisión de mapa: (meses)
Cadencia de minería de oportunidad: (meses)
Última investigación fundacional: (fecha)
Última revisión de mapa: (fecha)
Última minería de oportunidad: (fecha)
Última exploración de descubrimiento: (fecha)
Última revisión corta (mensual): (fecha) · próxima: (fecha)
Última revisión a fondo (trimestral): (fecha) · próxima: (fecha)
Próxima revisión programada: (fecha)
Recordatorio programado: (sí, dónde / no)
Disparadores activados desde la última revisión:
Lista de temas vistos: (ruta de temas-vistos.csv en la carpeta del proyecto)
Decisiones pendientes del dueño:
```

Debajo, una fila por revisión; no se sobrescribe:

| Fecha | Tipo | Periodo y fuente mirados | Qué se decidió | Responsable | Próxima |
|---|---|---|---|---|---|

## Errores frecuentes

- Tratar "hacer keyword research" como una sola tarea con una sola cadencia, sin distinguir fundacional / revisión de mapa / minería de oportunidad.
- Reconstruir el mapa temático completo cada vez que se detecta una keyword de oportunidad puntual.
- Dejar pasar un core update sin revisar si algún clúster necesita atención antes del ciclo programado.
- Aplicar la misma cadencia a un ecommerce de alta rotación y a un sitio de servicios profesionales estable.
- No registrar la fecha de la última revisión, perdiendo trazabilidad de cuándo tocaría la siguiente.

## Lista de revisión

- ¿Se distinguió qué tipo de keyword research corresponde (fundacional, revisión de mapa, minería de oportunidad)?
- ¿La cadencia elegida está justificada por el tipo de sitio y sector, no aplicada por defecto?
- ¿Se revisó si algún disparador de la lista ocurrió desde la última revisión?
- ¿Quedó registrada la fecha de la última revisión y la próxima programada?
- ¿Una anomalía puntual se atendió de forma focalizada, sin disparar una investigación fundacional innecesaria?


## Ampliación [ClickUp 2]: patrones de entrega observados

- **Release de keywords por convocatoria o temporada**: en tandas priorizadas, primero la matriz táctica (los programas o productos con prioridad comercial) y luego el resto.
- **KWR de lo que ha caído** como disparador de optimización: tomar los programas, URLs o productos que perdieron tráfico o resultados y hacer su KWR antes de reescribir.
- **KWR de prospecto «de lo general a lo específico»** por línea de negocio y un archivo por país; tipos pedidos: informativo / transaccional / mixto, cruzados con geolocalización / categoría / producto específico.
- **KWR por país** con una herramienta de pago si existe, más extracción de las keywords de las URLs de los competidores (una pestaña por sitio). Ver [onboarding-and-initial-audit.md](01-estrategia-y-arquitectura.md) para los cuatro tipos de KWR.
- **Depuración previa** de la lista de keywords cuando el contenido se genera a partir de un prompt acordado (p. ej. páginas de evento estacional).
- El game plan de contenido se rebalancea por escuela o tipo de producto y por país según dónde está la captación; la columna de URL es la fuente de verdad para publicar.

---

## Fuente original: `seo-strategy-and-maintenance-cycle.md`

# Ciclo SEO: de la exploración a la estrategia y al mantenimiento

Une lo que se investiga con lo que se planifica y se revisa. La exploración está en [keyword-research-exploration.md](09-keyword-research-hosted.md), la cadencia y los disparadores en [keyword-research-cadence-and-triggers.md](01-estrategia-y-arquitectura.md) y los OKR y el roadmap iniciales en [onboarding-and-initial-audit.md](01-estrategia-y-arquitectura.md).

**La skill no se ejecuta sola.** Cada revisión empieza cuando alguien la pide. Al cerrar una, ofrecer un recordatorio programado (evento de calendario o tarea programada de la plataforma que se use) con la próxima fecha y la frase para pedirla; se crea solo si el dueño lo pide. `scripts/scheduler.py` no sirve para esto: solo programa el recopilador de novedades.

```text
exploración → decisión del dueño → comprobación → URL y mapa → OKR, roadmap y calendario
  → revisión mensual → revisión a fondo → siguiente exploración, sin repetir lo visto
```

## 1. De la exploración a la estrategia

| Grupo de la exploración | Qué pasa | Estado |
|---|---|---|
| **Atacar pronto** | Va a la decisión del dueño; aprobado, pasa los pasos 2 a 5 | `pendiente de decisión` → `aprobado` |
| **Probar** | No es un compromiso: con el sí del dueño y los pasos 2 y 3, una pieza de alcance controlado, con hipótesis, métrica y fecha de revisión ([experimentos](07-medicion-y-decisiones.md#experimentos)). Con el resultado se aprueba o se descarta. **[Propuesta]** no abrir más pruebas de las que se puedan medir | `pendiente de decisión` → `en prueba` |
| **Descartar por ahora** | No entra. Se anota la razón y qué haría reabrirlo | `descartado` |

**1. Decisión del dueño.** Antes de entrar al mapa, a los OKR, al roadmap o al calendario, el dueño aprueba cada tema. Se le muestra: tema, quién lo busca, evidencia, pieza, esfuerzo, qué tiene que aportar y si exige **un servicio o un sector nuevo**. Sin respuesta queda `pendiente de decisión` y no entra. Aprobar el tema no basta para publicar un servicio: la página exige estructura mínima y un caso propio ([puerta de servicios](04-seo-tecnico.md)).

**2. Comprobar antes de comprometer.**

- **Volumen:** sin fuente se escribe «sin dato». No es cero ni motivo de descarte, pero ninguna meta, proyección ni prioridad puede apoyarse en él.
- **SERP:** leerla desde el país, con motor y localización verificados, y dar el veredicto ([keyword-research-serp-and-competitors.md](09-keyword-research-hosted.md)). Sin eso el tema no pasa de `quiza`: puede figurar en el plan como tarea de validación, no como página con fecha ni como resultado de un OKR.

**3. Qué URL lo atiende.** Cruzar con el inventario (sitemap y Search Console por página y consulta):

- Una URL ya responde esa intención → **actualizarla**, no crear otra.
- Dos URLs compiten → decidir si se fusionan o se diferencian antes de escribir: una frase raíz y una intención por URL.
- Ninguna la cubre → slug nuevo; una o dos páginas según las URLs comunes de la SERP.
- No cambiar una URL publicada sin evaluar redirección, enlaces, sitemap y canonical.

**4. Mapa temático.** Asignar el clúster, pasar los filtros de alcance y las cuatro dimensiones y definir sus enlaces internos ([topical-map-and-content-architecture.md](01-estrategia-y-arquitectura.md)). Si no encaja en ningún clúster, probablemente no pertenece al mapa.

**5. OKR, roadmap y calendario.**

- **OKR:** el tema sirve a un objetivo de negocio y su resultado es medible, con fecha. Una página nueva no tiene línea base: primero se mide que esté publicada e indexada, y después sus datos. Los KPI son parámetros de gestión, no garantías.
- **Roadmap** del trimestre: Ahora, Después, Prueba, No hacer ([modelo de priorización](07-medicion-y-decisiones.md#modelo-de-priorización)); antes actualizar lo que existe que crear.
- **Calendario:** `assets/templates/keyword-content-calendar.csv`; fechas y responsables en `assets/templates/seo-work-plan.csv`; cada tarea con [task-brief.md](11-plantillas.md).

### Lista de temas vistos

Vive en la carpeta del proyecto, nunca en la skill: `temas-vistos.csv`, desde `assets/templates/keyword-temas-vistos.csv` (`keyword,motivo,tema,estado,fecha,reabrir_si`). Entran los temas de los tres grupos, una fila por keyword y **siempre con motivo**; `estado` se actualiza cuando cambia.

La siguiente exploración la pasa a `kwr_limpiar.py --descartes`. El script solo reconoce la misma frase: las variantes se revisan a juicio. Cuando se cumpla `reabrir_si`, se quitan sus filas y se anota por qué. Sin scripts, el dueño adjunta el CSV y se compara a mano.

## 2. Ciclo de mantenimiento

| Cada cuánto | Qué se mira | Con qué | Qué se decide | Qué se entrega | Cuánto tarda |
|---|---|---|---|---|---|
| **Mensual** (revisión corta) | Search Console contra el periodo anterior, consultas nuevas, caídas, oportunidades, 14 y 28 días, errores técnicos | `scripts/gsc_solo_lectura.mjs` o exportación; indexación y rastreo | qué actualizar, escribir, corregir o no tocar | informe de una página y registro | no consta |
| **Cada 3 meses** (revisión a fondo) | el trimestre; SERP prioritarias; exploración sin lo visto, competidores y mapa según la tabla por tipo de sitio (ver «Encaje» más abajo) | exploración, SERP y mapa temático | qué entra, sale o se reintenta; OKR y roadmap siguientes | OKR y roadmap; resumen de exploración, mapa y lista de vistos cuando toque según la tabla | total: no consta. Partes, como orden de magnitud: KWR 2,5-3 h y competidores 0,5-3 h ([estimaciones](08-fuentes-y-gobernanza.md#estimaciones-orden-de-magnitud-no-compromiso)) |
| **Fuera de calendario** | lo que activó el [disparador](01-estrategia-y-arquitectura.md#disparadores-que-fuerzan-una-revisión-fuera-de-calendario) | según el caso | alcance [focalizado](01-estrategia-y-arquitectura.md#cómo-decidir-el-alcance-de-cada-revisión) | nota en el registro | no consta |

### Revisión mensual

1. **Periodos** de la misma duración (el mes cerrado contra el anterior) y, si hay datos, contra el mismo mes del año anterior.
2. **Exportar** los dos periodos con `--dimensiones page` (caídas) y con `--dimensiones query,page` (consultas y oportunidades). El script exporta, no compara. No mezclar totales de página y de consulta: Google anonimiza parte ([trampas de medición](07-medicion-y-decisiones.md#trampas-de-search-console-y-medición)). «Consulta nueva» es la que no salía en la exportación anterior; no prueba que antes no se buscara.
3. **Caídas:** seguir el [orden de diagnóstico](07-medicion-y-decisiones.md#diagnóstico-de-caídas) antes de culpar a una actualización.
4. **Oportunidades:** posición 5-20 y muchas impresiones con CTR bajo. Antes de ampliar una página, comprobar que no compite con otra.
5. **14 y 28 días:** artículos y cambios que cumplieron esa edad desde la última revisión, contra su línea base. Es una lectura temprana: la indexación puede tardar de 2 a 3 meses. Si salieron a redes, recoger de `social-content-system` las preguntas repetidas y las correcciones.
6. **Errores técnicos:** indexación, sitemap y 404 o 5xx (Search Console o rastreo; el extractor no los trae); `site_seo_gate.py --live` y `check_schema_single_block.py` sobre lo publicado.

Informe de una página (para entregar antes y después al cliente, [seo-report.md](11-plantillas.md)):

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
3. [Exploración de descubrimiento](09-keyword-research-hosted.md), excluyendo la lista de vistos.
4. SERP de las prioritarias (las nuevas y las del roadmap con captura vieja) y competidores.
5. Revisar el mapa temático.
6. Contrastar los OKR y fijar OKR y roadmap del trimestre siguiente, pasando lo nuevo por la sección 1.

**Encaje con la [tabla por tipo de sitio](01-estrategia-y-arquitectura.md#cadencia-orientativa-por-tipo-de-sitio) [Propuesta]:** la cita trimestral se mantiene para todos (pasos 1, 2 y 6, y del 4 la SERP de las prioritarias). La exploración, los competidores y el mapa (pasos 3, 4 y 5) siguen la columna «Revisión de mapa»: un sitio de 6 meses los hace un trimestre sí y otro no, y la tabla no cambia.

### Sitios pequeños o con poco tráfico

- **Cada mes** se revisa que nada se haya roto: indexación, errores, que el sitio responda, caídas bruscas; lo que cumple 14 o 28 días se anota sin concluir. No es minería de oportunidad.
- **Cada trimestre** (o más seguido, si la tabla por tipo de sitio pide revisiones más frecuentes) se decide con datos: qué actualizar, qué escribir y OKR; el mapa, con la frecuencia de la tabla por tipo de sitio.
- **[Propuesta]** «poco tráfico» es cuando un mes no da señal suficiente para comparar; no hay un umbral numérico.
- Una rotura o un disparador se atiende cuando aparece.

## 3. Registro del ciclo

Usar la [plantilla de registro](01-estrategia-y-arquitectura.md#registro-de-cadencia-por-proyecto): última y próxima revisión de cada tipo, qué se decidió y decisiones pendientes. Sin registro, la siguiente revisión no tiene con qué comparar.

## Lista de revisión

- ¿El dueño aprobó cada tema que entró, sobre todo los de servicios o sectores nuevos?
- ¿Lo que tiene fecha tiene SERP verificada, y lo que no tiene volumen dice «sin dato»?
- ¿Cada tema quedó asignado a una URL, sin dos URLs para la misma intención?
- ¿La lista de vistos y el registro quedaron al día?
- ¿Se dijo la próxima fecha y se ofreció el recordatorio?

---

## Fuente original: `topical-map-and-content-architecture.md`

# Mapa temático: arquitectura de contenido a nivel de sitio

## Índice

- Principio
- Estado de la evidencia
- Los tres niveles
- Definir el alcance antes de listar temas
- Dónde investigar subtemas
- El filtro de cuatro dimensiones
- Cómo armar el mapa paso a paso
- Priorización de ejecución
- Errores frecuentes
- Lista de revisión

## Principio

El mapa temático es la capa de planificación **por encima** del brief de una página individual (ver [content-brief-and-architecture.md](01-estrategia-y-arquitectura.md)) y del clustering de keywords (ver [keyword-research-and-query-mapping.md](01-estrategia-y-arquitectura.md)): responde qué temas cubre el sitio completo, cómo se relacionan entre sí y en qué orden se abordan, antes de que exista un calendario editorial o un brief puntual. Sin este documento, el clustering de keywords tiene insumos pero no un techo que le dé forma de conjunto.

## Estado de la evidencia

Framework editorial de un consultor SEO (Julián Durango, +10 años en SEO para ecommerce), consistente con la práctica extendida de "topical authority" / "topical maps" en la industria SEO. No es un estudio con datos controlados — es metodología de consultoría aplicada, presentada como tal.

## Los tres niveles

1. **Tema principal (pilar).** El paraguas que define el sitio o una sección relevante. Debe ser amplio para generar múltiples subtemas, pero específico para tener sentido con el negocio ("posicionamiento web para empresas", no simplemente "SEO").
2. **Temas de apoyo (clusters).** Las grandes categorías que cubren distintas facetas del tema principal. Cada uno se convierte en una página pilar que agrupa artículos relacionados.
3. **Subtemas (artículos individuales).** Piezas específicas que profundizan un aspecto concreto dentro de un cluster, cada una apuntando a una keyword o grupo de keywords con intención clara.

Referencia de tamaño orientativa (no regla rígida): 3 a 7 temas de apoyo, cada uno con 5 a 20 subtemas. Empezar con 30-50 subtemas bien filtrados es más manejable que partir con 300.

## Definir el alcance antes de listar temas

El error más común: listar subtemas sin haber fijado con precisión el tema central y sus límites. Preguntas para fijar el alcance:

- ¿Cuál es el enfoque del sitio, lo más específico posible?
- ¿En qué se quiere ser reconocido como experto?
- ¿Qué productos o servicios limitan el alcance temático?
- ¿Qué temas, aunque relacionados, **no** debería cubrir el sitio? (tan valioso como definir lo que sí)

Cada tema candidato pasa dos filtros antes de entrar al mapa:

- **Relevancia de marca:** ¿refuerza el posicionamiento como experto? ¿tiene sentido que el sitio hable de esto?
- **Potencial comercial:** ¿las personas que buscan esto podrían convertirse en clientes o leads?

## Dónde investigar subtemas

Ningún origen por sí solo es suficiente — cada uno tiene sesgos propios:

- **Herramientas de keywords** (Ahrefs, Semrush, etc.): datos duros de volumen, dificultad, potencial de tráfico.
- **IA generativa** (ChatGPT, Claude, Gemini): generación rápida de ideas masivas — usar para *brainstorming*, nunca como fuente de verdad sobre demanda real.
- **La propia búsqueda de Google:** autocompletar, "otras preguntas de los usuarios" (PAA), búsquedas relacionadas, panel de conocimiento — cada uno revela cómo Google ya entiende la estructura del tema.
- **Wikipedia y fuentes editoriales de referencia:** el índice de un artículo enciclopédico sobre el tema principal ayuda a ver cómo se estructura ese conocimiento.
- **Análisis de competidores:** qué publican y qué tráfico les genera — los huecos frente a ellos son oportunidad.

Esto es coherente con el orden de fuentes ya establecido en `keyword-research-and-query-mapping.md`; aplicarlo aquí a nivel de mapa completo, no solo de un clúster puntual.

## El filtro de cuatro dimensiones

Cada subtema candidato se evalúa en:

1. **Relevancia de marca** — ¿refuerza lo que el sitio representa?
2. **Potencial de negocio** — ¿la persona que busca esto está en algún punto del embudo de compra?
3. **Volumen de búsqueda** — sin necesidad de miles de búsquedas: cola larga con 50-200 búsquedas/mes puede ser muy rentable con alta intención comercial.
4. **Potencial de tráfico real** — cuánto tráfico se captaría realmente en el top 3 para ese clúster.

Regla práctica: si un subtema puntúa bajo en al menos dos de las cuatro dimensiones, se elimina del mapa. El volumen de búsqueda es solo una de las cuatro métricas — nunca el único criterio de inclusión.

## Cómo armar el mapa paso a paso

1. Agrupar los subtemas filtrados en 3-7 clusters. Si un subtema no encaja de forma natural en ninguno, probablemente no pertenece al mapa.
2. Si el sitio ya existe, revisar el sitemap y mapear cada URL existente al subtema correspondiente — muestra de inmediato qué está cubierto y qué huecos hay. Si tienes la skill `screaming-frog-seo` (opcional; no viene en gui-skills) con el MCP local de Screaming Frog, úsala para obtener el inventario real de URLs (indexabilidad, título, profundidad) en vez de trabajar solo del sitemap declarado.
3. Para cada subtema sin URL asignada, definir un slug propuesto — queda un inventario completo de lo que falta producir.

## Priorización de ejecución

Un mapa que se queda en documento es inútil. Tipos de tarea que resultan: crear páginas pilar faltantes, crear artículos nuevos, actualizar contenido existente con más profundidad, consolidar contenido redundante, implementar enlazado interno dentro de cada cluster (ver [internal-linking-and-conversion-paths.md](01-estrategia-y-arquitectura.md)).

Orden de prioridad sugerido:

1. Alta relevancia de marca **y** alto potencial comercial.
2. Alto potencial de tráfico que fortalece autoridad temática.
3. Subtemas informativos que completan cobertura.
4. Actualizaciones de contenido existente.

Revisar el mapa cada 3-6 meses — no es un documento de una sola vez.

## Errores frecuentes

- Incluir todo lo que tiene volumen sin pasar el filtro de cuatro dimensiones.
- Ignorar la intención de búsqueda al agrupar keywords parecidas pero con intención distinta.
- Construir un mapa de 300 subtemas inmanejable en vez de empezar acotado.
- Crear todo el contenido sin conectar con enlazado interno.
- Crear el mapa una vez y no revisarlo nunca más.
- Confundir mapa temático (documento estratégico completo) con cluster de contenido (un grupo de artículos alrededor de una pilar) — el mapa planifica todos los clusters, no es sinónimo de uno solo.

## Lista de revisión

- ¿El tema principal está definido con precisión, incluyendo qué **no** cubre el sitio?
- ¿Cada subtema pasó los dos filtros de alcance (relevancia de marca, potencial comercial)?
- ¿Se consultaron al menos tres fuentes distintas de investigación de subtemas?
- ¿Cada subtema puntuó en las cuatro dimensiones antes de entrar al mapa?
- ¿Las URLs existentes ya están mapeadas a su subtema correspondiente?
- ¿Existe un orden de prioridad de ejecución, no solo una lista?
- ¿Hay fecha de próxima revisión del mapa (3-6 meses)?

Fuente primaria: [Mapa Temático SEO: cómo crearlo desde cero](https://juliandurango.com/blog/mapa-tematico-seo/) — Julián Durango, 1 de marzo de 2026.

---

## Fuente original: `content-brief-and-architecture.md`

# Brief y arquitectura de contenidos

## Índice

- Brief obligatorio
- Diseño de la respuesta
- Encabezados
- Profundidad
- Evidencia
- Conversión
- Criterios de aprobación

## Brief obligatorio

```text
Proyecto:
URL o tipo de página:
Objetivo del negocio:
Audiencia:
País/idioma:
Consulta principal:
Intención principal/secundaria:
Journey:
Necesidad:
Nivel de conocimiento:
Objeción:
Respuesta central:
Diferenciador:
Entidades:
Preguntas secundarias:
Fuentes:
Contenido existente:
Competidores de referencia:
CTA:
Página siguiente:
KPI:
Fecha de revisión:
```

## Diseño de la respuesta

Orden recomendado, adaptable:

1. Resolver o enmarcar la pregunta.
2. Aclarar alcance y condiciones.
3. Desarrollar criterios o proceso.
4. Presentar evidencia y ejemplos.
5. Resolver objeciones.
6. Conectar con la siguiente acción.

No agregar secciones por costumbre. Cada bloque debe responder una pregunta o cumplir una función.

## Encabezados

Los encabezados deben:

- Describir el contenido que sigue.
- Mantener jerarquía.
- Ayudar a escanear.
- Usar lenguaje natural.
- Evitar variantes casi idénticas de la keyword.

Un H2 no necesita contener siempre la keyword exacta. No saltar niveles para lograr un estilo visual.

## Profundidad

Definir profundidad por:

- Complejidad de la decisión.
- Conocimiento de la audiencia.
- Riesgo del tema.
- Competencia y cobertura existente.
- Evidencia disponible.
- Formato.

No usar mínimos de palabras como sinónimo de calidad. Eliminar lo que no cambia comprensión o decisión.

## Evidencia

Asignar afirmaciones a fuentes antes de redactar:

| Afirmación | Evidencia | Fuente | Fecha | Limitación |
|---|---|---|---|---|
| Dato de mercado | Estadística | Primaria | AAAA-MM-DD | Muestra/país |
| Resultado del servicio | Caso verificable | Interna | AAAA-MM-DD | Contexto |
| Requisito | Norma/documentación | Oficial | AAAA-MM-DD | Vigencia |

## Conversión

El CTA debe ser la continuación lógica de la respuesta. Definir:

- Acción.
- Beneficio.
- Riesgo percibido.
- Información que necesita antes de actuar.
- Página o canal de destino.
- Evento medible.

## Criterios de aprobación

- Responde la intención.
- Tiene una promesa distinta.
- No contradice otras páginas.
- Las fuentes sostienen las afirmaciones.
- La estructura guía sin inflar.
- El CTA corresponde al journey.
- Existe un plan de enlazado y medición.

---

## Fuente original: `internal-linking-and-conversion-paths.md`

# Enlazado interno y rutas de conversión

## Índice

- Funciones
- Modelo de registro
- Anchor text
- Arquitectura
- Auditoría
- Conversión

## Funciones

Un enlace interno puede:

- Facilitar descubrimiento y rastreo.
- Explicar relaciones temáticas.
- Distribuir autoridad interna.
- Ayudar a completar una tarea.
- Guiar hacia consideración o conversión.

No agregar enlaces solo para alcanzar una cuota.

### Por qué distribuir autoridad interna importa (lógica de fondo)

Google ya no publica un valor público de PageRank, pero sigue usando indicadores de autoridad equivalentes: un enlace entrante es, en esencia, una recomendación, y esa autoridad se reparte entre los enlaces salientes de una página — más enlaces en una página, menor autoridad relativa transmitida por cada uno. Esto explica por qué la arquitectura pilar↔clúster de este archivo y del mapa temático (ver [topical-map-and-content-architecture.md](01-estrategia-y-arquitectura.md)) importa: concentrar enlaces relevantes hacia las páginas que sí deben posicionar, en vez de enlazar todo hacia todo, es lo que hace efectiva la distribución.

**Advertencia — técnica obsoleta a evitar:** ocultar o "enmascarar" enlaces con JavaScript como alternativa a `rel="nofollow"` (técnica de "PageRank sculpting" de la era 2008-2012) **no** es una práctica recomendada actualmente. Google rastrea y ejecuta JavaScript de forma rutinaria, por lo que no oculta nada del análisis del motor, y la intención de manipular artificialmente el reparto de autoridad por esa vía es contraria al espíritu de las directrices de enlaces de Google — puede leerse como un intento de manipulación de PageRank. Usar en su lugar los atributos que Google sí documenta oficialmente: `rel="nofollow"`, `rel="sponsored"` (enlaces pagados/afiliados) y `rel="ugc"` (contenido generado por usuarios).

## Modelo de registro

```text
URL de origen:
URL de destino:
Anchor:
Ubicación:
Relación:
Intención:
Journey:
Prioridad:
Estado:
```

## Anchor text

Describir el destino con naturalidad.

Preferir:

- conoce el proceso de diseño de marca
- guía para auditar el enlazado interno
- comparar planes de consultoría SEO

Evitar anchors genéricos cuando pierden contexto:

- haz clic aquí
- ver más
- enlace

Variar cuando el contexto lo permita, sin cambiar la promesa del destino. No repetir la keyword exacta artificialmente.

El atributo `title` del enlace es opcional; omitirlo si solo repite el anchor.

## Arquitectura

Diseñar relaciones:

- Pilar ↔ clúster.
- Servicio ↔ caso.
- Artículo ↔ servicio pertinente.
- Guía ↔ recurso práctico.
- Localización ↔ servicio disponible.
- Contenido nuevo ↔ páginas históricas.

Evitar páginas huérfanas y profundidades innecesarias.

## Auditoría

Revisar:

- Enlaces rotos.
- Redirecciones internas.
- Anchors ambiguos.
- Exceso de enlaces repetidos.
- Enlaces a páginas no indexables.
- Huérfanas.
- Canibalización de anchors.
- Enlaces que distraen del CTA principal.

## Conversión

El enlace siguiente debe corresponder al journey. Una guía temprana puede enlazar a una comparación antes del contacto. Una página de decisión debe ofrecer evidencia y una acción directa.

Medir no solo clics, sino calidad del paso:

- Continuación de sesión.
- Evento clave.
- Lead.
- Venta.
- Uso del recurso.



## Ampliación [ClickUp 2]: módulos dinámicos y flujo de implementación

- **Módulos dinámicos por carpeta** (se actualizan solos al añadir URLs), **artículos relacionados en cuatro grupos**, **menú replicado en el pie** y un **libro maestro de URLs por tipología** como insumo del enlazado.
- Flujo de trabajo observado: categorizar los artículos del blog por temática (una pestaña por temática) → enlazar **artículo ↔ artículo** y **artículo → producto o programa** (empezando por el área prioritaria) → enlazado con **banners** → ajustes. Hoja de implementación: URL origen · texto ancla y dónde ubicarlo · casilla «implementado».
- **Programas, productos o páginas con pocos enlaces:** con un rastreo, contar los entrantes por URL; añadir enlaces con ancla descriptiva desde la home, admisiones o categorías y 3-5 artículos con tráfico; medir antes y después (esfuerzo bajo, impacto alto). Requiere permisos de edición en las páginas de origen.
- Un bloque de «relacionados» sin taxonomía ni orden concentra el enlazado en unas pocas URLs: ver [measurement-traps-and-diagnosis.md](07-medicion-y-decisiones.md).
- **Sitio sin menú ni pie** (home por perfiles): compensar con páginas agrupadoras y enlaces en el cuerpo.
- Páginas agrupadoras de entidades (docentes, investigadores): una URL agrupadora y una interna por persona, con un módulo «carreras donde imparte» que enlace hacia la oferta; publicar solo perfiles aprobados.



## Auditoría del grafo de enlaces: orden de trabajo y mezcla de anchors (SEO Skills, 2026-10-30)

Origen: skill `internal-linking` de `seo-skills.com` (Jorge Jaramillo), reformulada; el repositorio no declara licencia. Valores **iniciales**, no estándar.

### Datos
- Reutilizar el rastreo existente o extraer de un sitemap (unas 100 URLs). Con **menos de 20 páginas**, el resultado de huérfanas es solo indicativo.
- Un sitemap ayuda a encontrar huérfanas que el rastreo no alcanza. Decir siempre la fuente de cada dato: rastreo, sitemap, analítica o inferencia.
- Métricas útiles por página: enlaces entrantes (orígenes únicos), profundidad de clic desde la home, páginas enlazadas solo desde menú o pie, zona del enlace, anchors genéricos y destinos fuera del rastreo.

### Seis frentes de análisis
1. **Huérfanas:** la prioridad más alta. Decidir caso por caso: enlazar (si es relevante), redirigir o eliminar (si es obsoleta o delgada), y nombrar las páginas de origen.
2. **Páginas de negocio con pocos enlaces:** comparar las que más enlaces reciben con las que deberían recibirlos.
3. **Faltan enlaces contextuales:** los del menú o pie aportan poco contexto; leer páginas relacionadas y proponer puntos de inserción.
4. **Clústeres:** pilar ↔ artículos en ambos sentidos, y artículos hermanos entre sí.
5. **Anchors:** genéricos ("haz clic aquí"), sobreoptimizados (siempre la misma coincidencia exacta) o poco descriptivos. Mezcla de referencia: exacta 10 a 20 %, parcial 30 a 40 %, marca o natural 20 a 30 %, genérica 10 a 20 %.
6. **Profundidad:** páginas importantes a más de 3 clics de la home.

Cada recomendación de enlace lleva **origen, destino, anchor sugerido, dónde (sección o párrafo) y motivo**, en tabla (ver también `assets/templates/internal-linking-matrix.csv`).

### Orden de prioridad
1. Huérfanas con tráfico o posiciones (retorno más rápido).
2. Páginas de negocio con pocos enlaces, enlazadas desde páginas con autoridad.
3. Cerrar clústeres.
4. Sustituir anchors genéricos en enlaces importantes.
5. Enlaces contextuales en contenido que ya recibe tráfico.
6. Ajustes de menú y pie (alcance en todo el sitio, poco valor por enlace).

### Puntuación (valores iniciales)
Parte de 100 y resta: 5 por cada 5 % de páginas huérfanas · 10 si más del 10 % de las páginas están a más de 3 clics · 10 si las páginas de negocio no tienen enlaces contextuales · 5 si más del 10 % de los anchors son genéricos · 10 si los enlaces internos llevan `nofollow` · 5 por cada destino interno roto. Mínimo 0.

### Reglas
- Nunca recomendar "añadir más enlaces internos" en abstracto: siempre origen → destino → anchor.
- No recomendar enlazar a páginas con `noindex` ni con canonical hacia otra URL.
- El canonical y el robots de una página se leen en los datos extraídos, no con un lector de texto.

---

## Fuente original: `onboarding-and-initial-audit.md`

# Onboarding SEO y auditoría inicial [ClickUp]

Origen: el Doc interno "Onboarding SEO" y unas 60 tareas de auditoría leídas a fondo, anonimizadas. Se usa en el modo `onboarding` y al empezar el modo `audit`.

## 1. Kickoff
- Se hace **después** de que el cliente llene el formulario de entrada. La reunión resuelve dudas del negocio, no recoge datos básicos.
- Participan las personas que asigna operaciones.
- Al salir hay que tener: accesos pedidos (GSC, GA4, GTM, CMS, hosting/CDN si aplica), competidores declarados por el cliente y objetivos de negocio.

## 2. Auditoría inicial en tres pasos
1. **Rastrear el sitio** (Screaming Frog con licencia y las API de GSC, GA4 y PSI conectadas). Se exporta a una hoja con **una pestaña por hallazgo**: encabezados (H1 ausentes o duplicados), metadatos sin optimizar, imágenes pesadas, códigos de respuesta (200/301/302/404/5xx), arquitectura y rendimiento por URL.
2. **Clasificar las URLs** por carpeta o tipo (servicio/producto, categoría, blog, legal, utilitaria). Cada grupo lleva un color, y se separan las **transaccionales** de las **evergreen**.
3. **Matriz de entendimiento**: una pestaña índice con las columnas `Hallazgo · Descripción · Link a la pestaña · Prioridad (Alta/Media/Baja) · Esfuerzo`. Esa matriz es el resumen para el cliente y sirve de backlog. Plantilla en `assets/templates/audit-understanding-matrix.md`.

Cada fila de la matriz pasa a ser una tarea con `assets/templates/task-brief.md` (ver `technical-audit-by-finding.md`).

## 3. Keyword research inicial
- Antes de buscar, encuadrar: sitio nuevo, existente o una sola intención; por perfil de comprador, dolor, motivación, forma de monetizar y viabilidad; qué acción deja dinero. Procedimiento completo: [keyword-research-serp-and-competitors.md](09-keyword-research-hosted.md).
- Se parte de una semilla genérica más el país. Se sacan las relacionadas y las **preguntas**.
- Columnas mínimas: `KW · Volumen mensual · Dificultad`. Se colorean las que tienen buena relación volumen/dificultad.
- **Cuatro tipos de KWR** (cada uno va a una pestaña):
  1. Producto o servicio, transaccional (páginas de servicio).
  2. Categoría, que define las secciones del blog.
  3. Long tail informativa, que alimenta el game plan de contenidos.
  4. Long tail transaccional (landings específicas, local, programático).
- La herramienta (Semrush, Mangools, Keyword Planner) se declara siempre. **Nunca se inventan volúmenes**: si no hay acceso, se escribe "sin dato" (principio 4).
- En entornos con IA, la ruta la eligen `keyword-research-ia-local-desktop.md` y `keyword-research-ia-web-hosted.md`.

## 4. Análisis de competidores en 7 pasos
1. Mirar la SERP local de las keywords principales para saber quién compite de verdad en el buscador, que no siempre es quien el cliente cree.
2. Hacer un overview de dominio por competidor: keywords top, tráfico estimado, backlinks y dominios de referencia.
3. Limpiar la lista: quitar marketplaces, medios y directorios que no compiten por el mismo servicio. Separar en dos niveles: **grandes** (se estudia su arquitectura) y **de tu liga** (se disputa su tráfico); desde uno débil, mirar quién compite con él y repetir.
4. **Keyword gap**: qué keywords tienen ellos y nosotros no.
5. Perfilar los sitios que enlazan a la competencia, que son la base de la prospección de link building.
6. Armar la matriz: índice, un dashboard por competidor y una carpeta de evidencias.
7. Para estudiar la estructura de páginas concretas, usar `rea-reverse-engineer`.

## 5. Siguientes pasos
- Pasar los objetivos de negocio a **OKR** (objetivo + 2–4 resultados medibles). Los KPI son **parámetros de gestión, no garantías**: se dice así en el entregable.
- Hacer el roadmap de la fase inicial: SEO técnico, contenidos, programático, local y posicionamiento en IA. Después, el cronograma de tareas (ver `agency-operating-methodology.md`).
- Priorizar las ganancias tempranas (principio 16).
- Los temas que salgan de una [exploración](09-keyword-research-hosted.md) entran a los OKR y al roadmap por el [ciclo](01-estrategia-y-arquitectura.md): antes, decisión del dueño, SERP y URL.
- Al cerrar la fase inicial, dejar fijadas y registradas las fechas de la revisión mensual y de la trimestral ([cadencia](01-estrategia-y-arquitectura.md)). La skill no se ejecuta sola: ofrecer un recordatorio programado.

## Matriz de insumos y plan [Sheets]
- La matriz de insumos tiene tres partes: índice de enlaces, accesos con casilla sí/no **sin credenciales** y matriz de productos con bloques por responsable. Ver `references/sheets-workbook-templates.md` §7.
- Plan y cronograma: `assets/templates/seo-work-plan.csv`; pendientes: `assets/templates/pending-tracker.csv`.
- Proyección de impacto (escenarios de leads 10/7/5/3 %): `assets/templates/traffic-opportunity-model.csv`.


## Ampliación [ClickUp 2]: handoff, insumos y variantes de KWR

- **Handoff de ventas a operaciones:** asistentes, qué se entrega, carpeta/cliente/canal, correo de bienvenida con un **cuestionario por servicio** (SEO, link building, pauta, GDD) y correo-resumen posterior.
- **Insumos en cuatro bloques:** entendimiento del negocio, diseño, SEO (con «palabras clave identificadas») y front; accesos concedidos a tres correos del equipo. Todo vive en **una matriz maestra** (pestañas: accesos, insumos/cuestionario, cronograma, resumen de entendimiento) y los entregables en **una carpeta** del cliente. Marcar el **plazo de entrega de insumos del cliente** como tarea para medir el retraso.
- **KWR de prospecto** pedido a veces en tres tipos (informativo / transaccional / mixto × geolocalización / categoría / producto), frente a los cuatro tipos del documento de onboarding: adoptar los que el contrato nombre.
- **Competidores:** variables a comparar = autoridad de dominio, palabras clave, nº de backlinks, dominios de referencia, tráfico mensual promedio; con varios países, 2-3 competidores por país.
- **Auditoría inicial:** añadir el ítem «revisar con Search Console las páginas clave para optimizar textos y keywords con consultas reales y rendimiento orgánico», y hacerla **por país** si hay varios mercados.
- **Benchmark y competencia de un sitio de oferta educativa:** extraer tipos de módulos, enlazado interno, uso de formularios y FAQs de los 3 mejores competidores por programa; el hallazgo alimenta a SEO y UX.
- **Auditoría comercial de un prospecto** y **exploración de un CMS ajeno**: ver [agency-operating-methodology.md](08-fuentes-y-gobernanza.md).

---

## Fuente original: `growth-driven-design-gdd.md`

# Growth-Driven Design (GDD) aplicado a SEO [ClickUp]

Origen: el Doc interno "Diseñando sitios web SEO / GDD" y las listas de la plantilla GDD, anonimizados. Se usa cuando un sitio nuevo o un rediseño se lanza por etapas en vez de hacerse de una vez.

## Entendimiento del negocio
- Ventas entrega el cliente a operaciones con el contexto comercial.
- Se reúnen los accesos y se hace el benchmark UX, la auditoría del sitio actual y el análisis de competidores (ver `onboarding-and-initial-audit.md`).

## Etapa 1 · Estrategia
- KWR, user persona y **arquitectura de información por intención** (ver `search-intent-and-customer-journey.md` y `topical-map-and-content-architecture.md`).
- Las páginas se clasifican por impacto:
  - **PAI**: páginas de alto impacto (home, servicios principales, conversión).
  - **PMI**: páginas de impacto medio.
  - **PBI**: páginas de bajo impacto.

## Etapa 2 · Launchpad
- Se lanzan **solo las PAI**, optimizadas (on-page, schema, medición), con un dashboard que tiene tres secciones:
  1. **Adquisición e interacción** (GA4).
  2. **Visibilidad**: impresiones, posición media y keywords (GSC).
  3. **Salud del sitio**: Core Web Vitals.
- El cliente aprueba por escrito antes de publicar (principio 14).

## Etapa 3 · Mejoras continuas
- Con los datos del dashboard se mejoran las PAI (CTR, contenido, conversión) y luego se construyen las PMI y después las PBI.
- Cada mejora se trata como un experimento: hipótesis, cambio, fecha de despliegue y medición antes/después (ver `analytics-search-console-and-decisions.md`).

## Roles
Gestor GDD (dueño del proceso), UX, UI, front y SEO. El SEO participa desde la estrategia, no al final.

## Regla
El sitio no se da por "terminado" al lanzarse. El Launchpad es el mínimo que mide, y el crecimiento se decide con datos.


## Ampliación [ClickUp 2]: detalle de las listas de la plantilla

Origen: lectura de las listas de la plantilla GDD y de su versión ligera (anonimizado). Las tareas de la plantilla son un **esqueleto** (objetivo, insumos con «insertar enlace», ubicación del entregable y «cargar el tiempo»); no traen campos personalizados, criterio de hecho ni prioridad, y solo el dashboard tiene un checklist real. Las horas de la plantilla (2022) son orden de magnitud, no resultados.

- **Secuencia con dependencias en Estrategia:** persona y journey dependen del KWR; los metadatos van **después** del contenido aprobado; el wireframe, después del contenido.
- **Clasificación funcional de URLs:** navegación · conversión · interacción; las URLs de mayor interacción alimentan la arquitectura y el plan de redirecciones.
- **Contenido del cliente:** taller de inducción al equipo de contenido + tres talleres de revisión + cuatro criterios de revisión (encabezados, caracteres por módulo, keywords, narrativa frente al objetivo del módulo).
- **Prototipo para desarrollo:** imágenes nombradas con keywords desde el diseño, exportación por página y activos descargables.
- **Auditoría en stage** antes del lanzamiento, en tres frentes (SEO, UX, Front), con la verificación de que la analítica está conectada. Ver [launch-checklist-new-site.md](04-seo-tecnico.md).
- **Mejoras continuas en cinco pasos:** línea base de métricas → cinco tareas de implementación por rol → scorecard → reporte. El UX audita Clarity en esta fase.
- **Dashboard:** objetivos del cliente → GA → GSC → Core Web Vitals; duplicar la plantilla, vincular GA4/GSC/ads y dar dos capacitaciones al cierre.
- **Handoff de operaciones (versión ligera):** una lista propia; las tres tareas de accesos e insumos quedan fundidas en una; tarea «Cliente - tiempo de entrega de insumos» como marcador del retraso del cliente; kick-off de socialización y cronograma GDD.
- Plantillas posibles (aún no creadas): brief de tarea GDD, tabla de estimaciones, checklist de revisión del contenido del cliente y checklist de auditoría previa en tres frentes.
