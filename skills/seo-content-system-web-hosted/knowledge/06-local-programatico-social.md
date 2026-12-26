<!-- GENERADO por tools/build_hosted.py desde skills/seo-content-system (v1.11.0, huella bbd9b8e1e233). NO EDITAR A MANO: cambia la skill o hosted-src/ y regenera con `python tools/build_hosted.py`. -->

# SEO local, programático y social search

Entidades y necesidades geográficas reales, páginas escalables con datos, y qué se entrega a redes al terminar un artículo.

---

## Fuente original: `programmatic-and-local-seo.md`

# SEO programático y local

## Índice

- SEO programático
- Matriz
- Calidad
- Indexación
- SEO local
- Páginas de ubicación
- Reseñas

## SEO programático

Crear páginas escalables solo cuando cada combinación responda una necesidad diferenciada y disponga de datos confiables.

Modelo:

```text
Head term × modificador × entidad/dato
```

Ejemplos de modificadores:

- Ubicación.
- Categoría.
- Uso.
- Integración.
- Comparación.
- Industria.
- Atributo.

No asumir que toda combinación merece una URL.

## Matriz

Registrar:

| Plantilla | Entidades | Fuente de datos | Intención | Diferencia útil | Indexar |
|---|---|---|---|---|---|
| Servicio + ciudad | Ciudades atendidas | Operación real | Local/transaccional | Equipo, cobertura, casos | Según calidad |

## Calidad

Evaluar:

- Demanda o necesidad.
- Utilidad específica.
- Datos únicos.
- Contenido editorial.
- Experiencia funcional.
- Enlazado.
- Mantenimiento.
- Riesgo de páginas vacías o duplicadas.

No imponer mínimos de palabras, KD, volumen, número de datos o cantidad de páginas como reglas universales.

## Indexación

Definir estados:

- Generar e indexar.
- Generar con `noindex`.
- No generar.
- Consolidar.

Retirar o consolidar páginas sin utilidad persistente.

## SEO local

Trabajar:

- Relevancia.
- Distancia.
- Prominencia.
- Datos de negocio precisos.
- Categorías y servicios.
- Horarios.
- Ubicaciones reales.
- Reseñas auténticas.
- Enlaces y menciones locales.

No afirmar que un mapa embebido, coordenadas en schema o repetición de ciudad modifica la distancia real.

## Páginas de ubicación

Cada página debe reflejar:

- Dirección o área de servicio real.
- Horarios.
- Contacto.
- Servicios disponibles.
- Equipo o proceso local.
- Evidencia local.
- Cómo llegar cuando sea útil.
- Diferencias operativas.

Evitar reemplazar únicamente el nombre de la ciudad.

## Reseñas

Solicitar reseñas honestas sin dictar keywords. No fabricar ni marcar reseñas no visibles. Responder con información y tono coherentes.



## Auditoría de Google Business Profile [Drive]
Usa una ficha de validación por variable, los atributos SÍ/NO y los productos a publicar: `assets/templates/gbp-audit.csv`. Ver `references/drive-deliverables-and-guidelines.md` §9–10.


## Ampliación [ClickUp 2]: publicación escalonada, logística de landings y GBP

Origen: landings geolocalizadas por país y ciudad de dos cuentas y un programático de e-commerce (anonimizado). Referencias hermanas: [education-program-seo.md](06-local-programatico-social.md) y [ecommerce-seo-multicountry.md](04-seo-tecnico.md).

### Publicación escalonada por país o ciudad
1. Subdirectorio por país con **hreflang** (`es-XX` + `x-default`) y **noindex hasta que el redactor edite** la página (evita que salga contenido de otro contexto).
2. Tarea explícita «Colocar INDEX» cuando el contenido propio está listo, y luego «Indexar en GSC» (solicitud por lote).
3. Tarea correctiva de hreflang si hace falta.
4. **QA de residuos de contexto** entre países (nombres de ciudad, moneda, normativa o ejemplos de otro mercado).

### Logística de contenido por ciudad
Brief: servicio · referente (la primera ciudad ya hecha) · objetivo (conversión) · lista priorizada de ciudades **en grupos de 4** · carpeta · archivos nombrados «Servicio | Ciudad» · dos hitos de entrega (primer grupo y total). Una tarea por ciudad para producción, más: textos de barrios (diferenciador local), preguntas frecuentes geolocalizadas, página agrupadora (`/locations` con H1 con servicio y alcance geográfico, párrafo sobre el pliegue, title con marca, meta con beneficio y cobertura, módulos de ciudades), solicitud de indexación por lote, seguimiento semanal recurrente, informe del programático y tarea de «solucionar problema». Programático por modalidad de servicio cuando aplica.

### Landings por evento estacional, ruta y cruce de frontera
Pillar page + una landing por sede + plantilla única; contenido generado con un prompt acordado en reunión y depuración previa de keywords; fecha dura y prioridad alta. Las páginas de ruta (origen → destino) y de frontera comparten plantilla; cambiar el CTA o el pliegue **después** de desplegar generó muchos reprocesos: congelar plantilla y CTA antes de duplicar.

### Multimercado
Con varios países: auditoría, KWR, metadatos y redirecciones **por país**; píxel y pasarelas por país; hoja de personalización por programa y país; guía de contenido por país (oportunidades, industrias, para qué sirve en el año actual). Con una plantilla de CMS que el cliente no puede modificar: solo contenido, sin módulos nuevos. Si el proveedor rompe traducciones por bloques huérfanos, abrir ticket y registrar el bloqueo con fecha.

### Google Business Profile: paso previo
Antes de optimizar una ficha: **documento de variables de la ficha** (categorías, servicios o productos, atributos, fotos) y **lista de requerimientos al cliente** (qué falta). Auditar todas las fichas, definir la sede principal y dejar el listado de acciones e insumos. Crear «productos» en la ficha por categoría de oferta con una imagen por categoría.

---

## Fuente original: `education-program-seo.md`

# SEO para oferta académica: programas como unidad de trabajo [ClickUp 2]

Origen: tres años de listas de SEO de dos universidades (una con 98 programas), su rediseño web y sus landings de pauta (anonimizado). **Cobertura parcial:** quedaron sin leer las listas de otras universidades; las secuencias de rediseño salen en parte de títulos de tarea. Complementa [programmatic-and-local-seo.md](06-local-programatico-social.md), [editorial-pattern-long-form.md](02-redaccion-y-estilo.md) y [migration-redirects-and-validation.md](04-seo-tecnico.md).

## Índice

- Principios
- Priorización por dato comercial
- Ficha de acción del plan por programa
- Keyword, metadatos y schema por programa
- Programas hermanos y canibalización
- Modelo de página de programa
- Gate de QA de páginas de programa
- Contenido: entrevistas, artículos y ciclos propedéuticos
- Landings geolocalizadas por país
- Matriz maestra de oferta académica
- Rediseño con foco SEO
- Operación con CMS ajeno

## Principios

1. **El programa académico es la unidad de optimización**, no la página suelta ni la keyword.
2. El catálogo oficial vigente es la fuente de verdad para nombres, planes de estudio y créditos. Validar el catálogo **antes** de asignar tareas (apareció en una lista priorizada un programa que no existía).
3. Quitar las promesas no sostenibles (p. ej. salariales) y mantener coherentes los avisos de acreditación, licencia y convocatoria; ver [editorial-quality-gates.md](02-redaccion-y-estilo.md).
4. Consistencia de tratamiento (tuteo o usted) en todos los textos: el cliente lo reclamó.

## Priorización por dato comercial

Ordenar los programas por **el dato del negocio, no solo por tráfico**: primero los que **cayeron a cero matrículas orgánicas** en el mes (pregrados y tecnologías), después los posgrados sin matrículas en dos meses. Los programas que **no se van a pautar** reciben un plan de acciones aparte para impulso orgánico, rendimiento y conversión. Un «KWR de programas que han caído» sirve de disparador de optimización. En una oferta con varias escuelas o países, rebalancear el game plan según dónde está la captación (p. ej. más negocios y doctorados si ahí están más programas y matrículas) y dejar una fila de comentarios del cliente dentro del game plan.

## Ficha de acción del plan por programa

Plantilla de tarea para un sprint de acciones (se crean varias el mismo día tras la reunión de seguimiento):

```text
Acción: [verbo + qué + cómo]
Programas: [lista numerada; tachar los inexistentes]
Entregable: [artefacto + criterio, p. ej. «N propuestas aprobadas y publicadas»]
Carpeta: [enlace]
Esfuerzo: [Bajo|Medio|Alto] | Impacto: [Bajo|Medio|Alto]
Qué necesitamos del cliente: [insumo]
```

Orden implícito del sprint: (1) mapa de keywords por programa (insumo de todo) → (2) title/meta/H1 por lotes → (3) schema en plantilla → (4) FAQs desde consultas reales → (5) diferenciación de programas que compiten → (6) enlazado interno hacia programas con pocos enlaces → (7) game plan multiformato de entrevistas. **Registrar la fecha de publicación** de cada lote para medir en Search Console.

## Keyword, metadatos y schema por programa

- **Keyword por programa:** principal + 2-4 secundarias = nivel + disciplina + modalidad + ciudad, con volumen y posición actual. Hoja: programa · URL · principal · secundarias · volumen · posición. KWR separado por nivel (pregrado, posgrado, virtual) y por marca/especialidades. **Release de keywords por convocatoria**: tanda 1 con la matriz táctica; tanda 2 con el resto de programas de la convocatoria.
- **Metadatos:** reglas del cliente (en un caso: título 58 caracteres, metadescripción 140) en vez de un rango universal; ver [on-page-metadata-and-urls.md](03-on-page-y-datos-estructurados.md). No tocar el nombre oficial del programa; un H1 duplicado se corrige en la plantilla.
- **Schema:** `EducationalOccupationalProgram` (nombre, nivel, duración, modalidad, ciudad) en la **plantilla**, una sola vez, y `CollegeOrUniversity` en la home; validar todas las URLs **en lote** en el validador de schema.org. Ver [schema-markup-for-ai-citation.md](03-on-page-y-datos-estructurados.md).
- **FAQs:** 4-6 preguntas por programa a partir de **consultas de Search Console con impresiones que la página no responde**.

## Programas hermanos y canibalización

Para pares o tríos que compiten (especialización frente a maestría del mismo campo, áreas vecinas): revisar las consultas compartidas, definir el ángulo de cada uno y añadir un bloque corto **«¿Cuál elegir?»** con enlaces cruzados, **validado por la facultad**. Entregable: informe de consultas compartidas por par.

## Modelo de página de programa

Módulos de referencia: descripción y por qué estudiarlo · conocimientos que adquirirá · salidas profesionales (en qué puede desempeñarse) · perfil ideal · convenios · docentes (perfiles) · plan de estudios (módulo propio) · tabla de créditos · programas relacionados · países y ciudades desde donde se puede cursar · FAQs · formulario con prueba por programa · bloque de «convocatoria cerrada» si aplica · banner con el idioma de la oferta · versión ES/EN.

- **Orden de H2:** primero el valor para el usuario (qué aprenderá, salidas, convenios) y después «desde dónde estudiar».
- H2 internos **más cortos** que los H2 de SEO cuando los títulos largos se ven mal (compromiso SEO/UX).
- Cuando la estructura de URLs del sitio es deficiente, definir una **plantilla mínima de contenido** (contenido + metadatos + 5-6 módulos + FAQs), optimizar un programa de referencia y replicar por programa en documentos.
- Datos concretos y diferenciadores, no objetivos y beneficios genéricos repetidos entre programas.
- Banners CTA: 2 por artículo (tras un H2 relevante y al final); archivos con el nombre exacto del programa; el CTA enlaza al formulario del programa o abre el modal.

## Gate de QA de páginas de programa

Tras un montaje masivo (decenas de concentraciones en pocas semanas) una auditoría abrió ~54 tickets de reproceso (23 % de las tareas del año). Los errores se repiten, así que **ninguna página pasa a «en revisión» sin esta lista, con una captura como evidencia por punto**:

- plan de estudios correcto (no el de otra concentración; módulos compartidos entre páginas no son error);
- idioma de cada bloque (nada en español en la página en inglés: notas al pie, encabezados, FAQ);
- H1/H2 únicos;
- 301 de la ruta vieja y entrada en el sitemap;
- menú: sin ítems muertos ni que apunten a la versión del otro idioma; programa en la escuela correcta;
- estado de convocatoria correcto (hubo avisos de «admisiones cerradas» en programas activos);
- PDF vigente, sin duplicados ni nombre antiguo;
- logos y textos de plantilla retirados (placeholders); sin promesas residuales;
- nombres consistentes; enlaces rotos.

## Contenido: entrevistas, artículos y ciclos propedéuticos

- **Entrevista a un decano o experto = motor de contenido** con cinco salidas (blogpost, presentación, resumen ejecutivo, tabla de datos, infografía); ver [sme-interview-guide.md](11-plantillas.md). **SEO revisa las preguntas antes de entregarlas** para sacar keywords naturales, dudas frecuentes y datos duros.
- **Ciclos propedéuticos** (técnico → tecnólogo → profesional, con homologación): añadir 2-3 rutas de formación al contenido. Bloque por ciclo: nombre de la salida · lo que sabrás hacer (3) · dónde podrás trabajar. Se puede explicar el valor de cada ciclo **sin mostrar el plan de estudios**. En una landing, el titular vende **al profesional**, no al técnico; nombrar los tres niveles; módulo bajo el pliegue; ocultar testimonios genéricos repetidos.
- **Artículos de pregrado**: ángulo campo laboral, salario y perspectivas en el país + año (los pregrados no tienen especializaciones).
- **Pipeline podcast → artículo** (una tarea por paso): ficha del episodio → imágenes de encabezado (web y LinkedIn) → ficha con botón de descarga de PDF → recursos del podcast (PDF) → versión artículo en el CMS → versión LinkedIn → programas relacionados.
- **Artículo + versión LinkedIn** como entregable estándar de contenido propio: versión reducida que enlaza a los programas y al home.
- Criterios editoriales que el cliente aplicó (convertir en gate): ortografía y puntuación; repetición de la keyword exacta (una aparecía ~30 veces en un documento); redundancia; claridad; cifras con cita; consistencia tuteo/usted. Mantener un documento vivo **«Ajustes genéricos»** con las reglas surgidas del feedback y referenciarlo en cada tarea de ajuste; resaltar en verde lo cambiado para que lo siga quien maqueta.

## Landings geolocalizadas por país

Para programas replicados por país en un CMS donde la plantilla no se puede cambiar (**solo contenido, sin módulos nuevos**):

- Estructura: validadores de números (estudiantes, ciudades) · ciudades del país · testimonios y reseñas · industrias del país que más demandan el programa · FAQs geolocalizadas · mapa o tarjetas por país.
- Guía de contenido por país: oportunidades comerciales, industrias y sectores con mayor impacto, quién cursa el programa, para qué sirve en el año actual.
- Hoja de personalización: país · programa · responsable · fecha · documento · URL de la versión por país. Competidores: 2-3 por país.
- **Publicación escalonada**: subdirectorio por país con hreflang (`es-XX` + `x-default`), **noindex hasta que el redactor edite** (evita residuos de contexto de otro país), tarea «Colocar INDEX» y luego «Indexar en GSC»; QA de residuos de contexto entre países. Detalle en [programmatic-and-local-seo.md](06-local-programatico-social.md).
- Si el proveedor del CMS rompe traducciones (bloques huérfanos), abrir ticket y registrar el bloqueo con fecha.

## Matriz maestra de oferta académica

Hoja con **una pestaña por nivel**; columnas: programa · URL actual · **URL de pruebas** (nuevo slug) · metatítulo · meta descripción · imagen. **Nuevas columnas siempre a la izquierda** (no rompe fórmulas). Una sola matriz sirve para redirecciones, metadatos e imágenes, y para el seguimiento de aprobación por color: **verde** aprobado · **azul** comentarios del cliente por atender · **naranja** ajustado y listo para reenviar · **amarillo/rojo/rosado** pendientes; más una columna «implementado». Las tareas apuntan a la pestaña, no copian datos.

Reglas de imagen destacada: `.webp`, menos de 100 kB, nombre en minúscula sin tildes, `ñ`, símbolos ni espacios, palabras separadas por guion medio y **nombre = nombre del artículo**; enlace en una columna de la hoja para que SEO la implemente. Ver [image-seo-and-accessibility.md](03-on-page-y-datos-estructurados.md).

## Rediseño con foco SEO

Secuencia observada: **auditoría base** (hoja) → talleres internos y con el cliente por sección y por perfil (la institución, estudiantes, docentes, egresados) → **documento único de arquitectura** → tres propuestas visuales (el cliente elige «opción N» por módulo y el equipo responde por escrito con el criterio de UX) → UI kit → sprint con el cliente quincenal → WordPress + constructor visual en **subdominio de pruebas** → matriz de programas con nuevos slugs → maquetar plantillas → **QA por plantilla** con capturas marcadas → ajustes → metadatos de todos los programas → imágenes por programa.

- Tipos de plantilla definidos **antes** de maquetar: agrupadora (pregrado, facultad), interna (programa, facultad) y perfil (estudiantes, docentes, egresados).
- **Congelar y firmar el árbol del menú** en el documento de arquitectura antes de maquetar, y fijar el criterio de hecho de «ajustes de menú» como «estructura = documento de arquitectura». Sin eso la tarea se repitió cinco veces.
- Módulos del home institucional: banner editable (desktop/móvil), buscador por oferta formal y no formal, accesos rápidos (calendario de admisiones, pagos, apoyo financiero, inscripción), unidades de negocio, vinculaciones (internacionalización, proyección social, bienestar, investigación, biblioteca), noticias con categorías, eventos, alianzas (logos con enlace), pie con sedes y PQRS.
- Plugins y funciones de sitio universitario (accesibilidad, íconos flotantes de contacto, traductor): tabla plugin · vista previa · gratis/pago · alternativa · comprobado.
- Decisiones de diseño razonadas por escrito (tamaño de párrafo 16 pt como óptimo web, 14 pt solo en tarjetas; íconos de tamaño único y visible; tipografía institucional verificada contra el manual de marca).

## Operación con CMS ajeno

- **Riesgo de migración por falta de acceso al CMS** (administrado por un proveedor): registrarlo como dependencia del cliente y **escalar por correo antes** de que avance la migración. Sin acceso no hay redirecciones.
- Captura de formularios en un CMS cerrado: JavaScript que captura los campos (incluido el acudiente en menores) y los envía a un automatizador; **piloto con un programa**; campos desplegables por especialidad, ciudad y modalidad.
- Entornos PRE y PRO sin fusión: crear directamente en producción con «publicado» desmarcado para que quede oculto; probar el formulario con el código del programa y reportar correo y hora.
- Informes: el semestral lleva una diapositiva de tráfico de pregrados y otra de posgrados; el mensual compara con el mes anterior y con el objetivo del semestre.

---

## Fuente original: `social-search-and-copywriting.md`

# SEO y redes: qué se entrega y qué vuelve

El método completo de redes (estrategia, ganchos, guiones, comunidad, calendario, medición) está en la skill `social-content-system`. Aquí queda la parte de SEO y, al final, una guía mínima para cuando esa skill no está disponible en el entorno.

## Tres modos

- **Solo SEO:** página o artículo. No hace falta nada de redes.
- **Solo redes:** no hay artículo. Se usa `social-content-system`; de aquí toma, si la pide, la intención del tema. Sin esa skill, la guía mínima.
- **Unidas:** el artículo da piezas que llevan a él, y las preguntas de la gente mejoran el artículo.

## Paquete para redes

Se entrega al terminar un artículo que saldrá a redes, con la página **ya publicada y abierta**:

```text
URL y fecha en que se comprobó:
Pregunta principal (como la dice la gente):
Intención y etapa:
Qué debe hacer quien lo lee:
Ideas clave (3 a 7), cada una con:
  - la sección del artículo donde está
  - la prueba y su fuente
  - lo propio que se puede mostrar (foto, caso, demostración)
Lo que el artículo NO cubre:
Avisos obligatorios (riesgo, salud, legal):
```

Condiciones para que funcione:

- Cada idea se entiende sin leer el resto. Si no, no sirve para una pieza.
- El artículo tiene algo que la pieza no puede dar entera: tabla, pasos, comparación, plantilla o caso. Si no lo tiene, no hay razón para visitarlo: mejorarlo antes.
- No se resume el artículo entero en un carrusel ni se promete lo que la página no trae.

## Enlace y medición

- Enlaces con `utm_source` (la red), `utm_medium=social`, `utm_campaign` (el artículo) y `utm_content` (la pieza). Nunca en enlaces internos ni con datos personales.
- En Google Analytics se mira cuánta gente llegó desde cada red y qué hizo después. Un enlace compartido en el perfil no dice qué pieza trajo la visita.
- Dónde se puede enlazar cambia por red y por cuenta: comprobarlo en la ayuda oficial antes de prometer «enlace en la descripción».
- **Search Console** admite desde julio de 2026 propiedades de Instagram, TikTok, X y YouTube, que verifica el dueño de cada cuenta. Muestran cómo aparecen esos posts **en Google**, no dentro de la red ([ayuda oficial](https://support.google.com/webmasters/answer/17148418?hl=en), abierta el 2026-12-26).

## Lo que vuelve al artículo

| De redes llega | Decisión de SEO |
|---|---|
| Pregunta repetida sin respuesta en el artículo | añadir sección o pregunta frecuente |
| Pregunta con vida propia | pasarla por exploración de keywords; no crear la página solo por eso |
| La gente usa otras palabras | revisar subtítulos y título con datos de búsqueda |
| Corrección o dato nuevo | verificar en la fuente, actualizar y poner fecha |
| Una pieza lo explica mejor | incrustar el video en esa sección, con texto alrededor |

Comentarios, vistas o «me gusta» **no son volumen de búsqueda**: se anotan como señal social, con red y fecha, y no se mezclan con las cifras de keywords.

## Afirmaciones sobre algoritmos

No se escriben como hecho sin: plataforma, fuente oficial, fecha, mercado y tipo de cuenta. Si falta algo, van como hipótesis.

## Guía mínima de redes (sin `social-content-system`)

Para buscar en redes o adaptar un artículo cuando solo está esta skill. Decir que es la versión reducida: no cubre estrategia, comunidad ni calendario.

**1. Investigar la búsqueda social**

- Reunir frases tal como las dice la gente: comentarios, mensajes y preguntas de venta propios; sugerencias del buscador de cada red, escritas a mano; consultas de Search Console.
- Anotar cada frase con red, fecha y veces que apareció, sin nombres ni usuarios. Sin dato, se escribe «sin dato».
- No automatizar la recolección ni copiar listas, comentarios o datos de las plataformas; revisar sus términos vigentes.

**2. Adaptar el artículo**

- Cada pieza responde **una** pregunta y se entiende sola: da una respuesta útil, dice qué falta y dónde está en el artículo.
- Se adapta por red la apertura, la duración, el formato visual, los subtítulos, la densidad y la llamada a la acción.

**3. Gancho**

- Nombrar el problema, mostrar el resultado, contrastar opciones, hacer una pregunta real o enseñar la prueba. Imagen, texto en pantalla y primera frase apuntan a lo mismo.
- Lo prometido está dentro de la pieza. Sin promesas extremas ni fórmulas «ganadoras»; la duración ideal se mide con datos propios.

**4. Llamada a la acción:** una por pieza, según el momento: guardar o compartir, ver el artículo, comparar, pedir información, reservar o comprar. «Comenta una palabra» solo si existe de verdad la entrega.

**5. Puerta de calidad (antes de entregar; si falla, se reescribe o se descarta)**

- Se sabe para quién es y qué le resuelve.
- Trae algo propio y comprobable (caso, dato, demostración); nada inventado.
- Cada dato tiene fuente abierta y fecha.
- Lo prometido está en la pieza y en el artículo publicado.
- Una persona la leyó completa, con el texto, los medios y los subtítulos finales. Se anota pieza, versión, qué se corrigió, quién y la decisión; si algo cambia, se repite.

**6. Medir:** comparar con lo propio, no con ajenos: retención, búsquedas, visitas de perfil, clics al artículo, contactos y ventas. Lo que no se puede atribuir a una pieza no se reparte.
