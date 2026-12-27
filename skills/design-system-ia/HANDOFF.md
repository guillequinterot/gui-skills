# HANDOFF — design-system-ia

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`. Historial de cambios → `CHANGELOG.md`.

## 1. Qué es y cuándo se usa

Skill **propia** del mantenedor, **sub-skill de `direct-visual-design`** (la principal y orquestadora de diseño). Cubre todo trabajo de **sistemas de diseño**: decidir si hace falta uno, definirlo desde un brief, auditarlo, escribir el contrato de cada componente, construirlo y documentarlo (HTML+CSS, WordPress, Astro, React/Next.js y Figma), verificar paridad código↔Figma, accesibilidad y estado, dejarlo legible para agentes y medirlo. Cuando se pide algo de sistemas de diseño, o se la nombra, **su proceso es obligatorio**.

Nace de analizar el sistema de código abierto **Helix** (MIT, de Marta Conde) y sus fuentes asociadas, contrastando cada referencia con fuentes primarias. Helix es un **ejemplo trabajado**, nunca un estándar ni una dependencia. Créditos y licencias: `CREDITOS.md`.

**Receta corta:** clasificar (perfil de proyecto `website` / `app` / `sistema compartido`; perfil de gobierno `individual` / `equipo`; fuente de verdad) → elegir modo (`auditar`, `definir`, `contrato`, `construir`, `verificar`, `documentar`, `medir`) → leer solo su referencia → ejecutar → verificar con lo que haya y declarar lo no verificado → entregar sin publicar (se pregunta el destino) → registrar.

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh`); no se copia a mano. El instalador enlaza `~/.claude/skills/design-system-ia` al clon. `scripts/install.py --check` detecta ese enlace y no copia nada.
- Dependencias externas:
  - **Python 3.9+**, sin paquetes adicionales (los scripts usan solo la biblioteca estándar).
  - **Figma (opcional):** conector Figma MCP de la sesión; es *deferred* (se carga con `ToolSearch`) y `figma:figma-use` se carga **antes de cada** `use_figma`. Solo lectura por defecto; escribir exige previsualizar y aprobar.
  - **Publicación (opcional):** `cpanel-guillequinterot` o `ftp-los-creativos` para hosting, con su autorización por tarea; Google Drive con el enlace que indique el usuario.
  - **No necesita** navegador headless, Storybook ni Playwright en esta versión.
- Carpeta de la skill:

| Ruta | Contenido |
|---|---|
| `SKILL.md`, `references/` (9), `templates/` (17 + índice), `scripts/` | Núcleo |
| `HANDOFF.md`, `HANDSHAKE.md`, `CHANGELOG.md`, `CREDITOS.md` | Este estado y los créditos |
| `proyectos/` | `INDICE.md` + una ficha por caso (solo código `caso-ds-NN`) |
| `memoria/` | `preferencias-aprobadas.md`, `inbox-aprendizajes.md` |
| `conocimiento/` | `README.md` y `hallazgos-verificados.md` |
| `ejemplos/` | Ejemplos anonimizados por caso |

- La investigación completa (fichas, transcripciones, matriz de síntesis, copia local de Helix y su prueba) **no se publica**: vive en la carpeta local del mantenedor.

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-10-26 | Nombre `design-system-ia`; sub-skill de `direct-visual-design`; su proceso es obligatorio ante sistemas de diseño | Guillermo Quintero | Una sola skill para todo el ciclo, bajo la orquestadora de diseño |
| 2026-10-27 | Alcance: método agnóstico con perfil reducido para Figma, WordPress, HTML+CSS (y JS), Astro, React y Next.js; Helix como ejemplo, no se empaqueta | Guillermo Quintero | Es el stack de trabajo real |
| 2026-10-27 | Verdad por defecto: contrato/código primero, configurable y registrada por proyecto | Guillermo Quintero | Encaja con su flujo HTML → Figma |
| 2026-10-27 | Tokens de componente opcionales según el perfil de proyecto; `website` lleva 2 capas, componente final con sus estados y contrato mínimo | Guillermo Quintero | Un sitio no necesita la maquinaria de una aplicación |
| 2026-10-27 | Regla de salto entre perfiles: señales, avisa, nunca cambia sola | Guillermo Quintero | Evitar tanto la sobreingeniería como quedarse corto |
| 2026-10-27 | Dos perfiles de gobierno; `individual` por defecto y se presenta primero; se elige al arrancar | Guillermo Quintero | Casi todo su trabajo es individual |
| 2026-10-27 | Handoff con definición propia, **marcada como inferencia** hasta probarla en un caso real | Guillermo Quintero | Ninguna fuente lo define |
| 2026-10-27 | Publicar = preguntar el destino (hosting, Google Drive con su enlace, o Figma) | Guillermo Quintero | Es publicar contenido; el hosting exige permiso por tarea |
| 2026-10-27 | Todo se reexpresa y se atribuye; cada referencia se contrasta con fuentes primarias y declara «Contrastado / No contrastado» | Guillermo Quintero | Casi todo vino de una sola autora |
| 2026-10-27 | Contrato completo con JSON Schema 2020-12; la raíz prohíbe campos desconocidos y los objetos anidados admiten extras; esquema y validador en `scripts/` | Guillermo Quintero | Atrapar errores de escritura sin frenar la extensión |
| 2026-10-27 | `indice-llms.txt` es plantilla normal; `llms.txt` se trata como propuesta, no estándar | Guillermo Quintero | Capa de descubrimiento separada de la de instrucción |
| 2026-10-27 | Primer caso real: el sitio web propio del mantenedor (`caso-ds-01`); la página de documentación lleva `noindex` y solo se sube con autorización expresa | Guillermo Quintero | Probar `website` + `individual` |

## 4. Registro de trabajos

> Una entrada por trabajo terminado o implementado y aprobado. Solo se agregan entradas al final; las
> correcciones van como entrada nueva. Casos solo con código `caso-<tipo>-<NN>`. Formato:
> `templates/entrada-de-trabajo.md` del repo. Se escribe con `tools/log_job.py`.

<!-- registro:inicio -->

### 2026-10-27 · caso-ds-01 · guille

- **Qué se hizo:** Primera prueba real de la skill con el sitio propio del mantenedor (Astro): plan de arranque, 4 contratos minimos, vocabulario con verificador (5 usos no canonicos), contraste de 14 pares, auditoria con 11 hallazgos y entrega estandar: biblioteca de modulos navegable (menu lateral, logo y colores del cliente, referente visual por modulo, botones Copiar HTML/CSS/JSON/prompt, Ver codigo y CSS del modulo) mas capa para IA (sistema.json, llms.txt, AGENTS.md) subida a una ruta noindex del propio sitio
- **Salió bien:** Extraer el HTML y el CSS reales del sitio evito redibujar componentes; el QA de la pagina real (consola, 320 px, copias, menu movil) encontro defectos que la copia local no mostraba; una herramienta externa de lectura de URLs listo los 11 modulos desde llms.txt
- **Salió mal / incidencia:** El primer panel de codigo era ilegible (el estilo de codigo en linea daba fondo claro a texto claro); la tarjeta que compone un boton salio sin boton hasta declarar dependencias de CSS; un lector que convierte la pagina a texto no ve el HTML de los componentes Incidencia: El verificador de contratos del sistema de referencia no valida el esquema completo; el boton de cerrar el cajon movil apuntaba al boton equivocado; la skill no admitia un sitio de un solo tema en contraste.py
- **Regla candidata:** La entrega de documentacion de un sistema es una carpeta con logo del cliente y capa para IA (sistema.json, llms.txt, AGENTS.md), no solo una pagina
- **Herramientas:** Claude Code, Python 3, Edge headless, navegador integrado

### 2026-11-12 · caso-ds-02 · guille

- **Qué se hizo:** Segundo caso real, perfil website + gobierno individual (Astro 5, CSS nativo, ES/EN). Se definió el sistema desde el código existente: AGENTS.md, sistema.md, tokens.md (117 tokens generados desde tokens.css), 13 contratos mínimos, vocabulario propuesto, checklist, llms.txt y 3 scripts de verificación (generar tokens, valores crudos, orquestador). Se copió la skill dentro del proyecto para que otra IA en otra PC la instale.
- **Salió bien:** Contrato mínimo de 7 campos funcionó para website. Los scripts detectaron lo que la revisión a mano no: nombres de clase inventados en 3 contratos y 5 props desviadas del vocabulario (10 usos). Derivar de los .astro reales (código como fuente de verdad) evitó inventar. Contraste de 11 pares y 13 contratos verificados con scripts.
- **Salió mal / incidencia:** Contratos redactados primero de memoria contenían nombres de clase inexistentes (corregidos tras el script). Cifras de uso del vocabulario salieron mal la primera vez. El checker no compara props de contratos con el código; contraste sobre fotos y estados en navegador no se verificaron. La biblioteca de módulos no se generó (pendiente de decisión del usuario). Incidencia: valores crudos legítimos (máscara #000, 0.01ms de reduced-motion, página-puente) hay que explicarlos en el informe porque el revisor los marca como errores
- **Regla candidata:** En website con código existente: generar tokens.md con script y validar nombres de clase de cada contrato contra el CSS real antes de darlo por escrito.
- **Herramientas:** validar_contrato.py, contraste.py, vocabulario_check.py, scripts propios del caso

### 2026-12-14 · caso-ds-03 · guille

- **Qué se hizo:** Auditoria de un UI kit ya montado en Figma (perfil website, gobierno individual, fuente de verdad la guia PDF del cliente): contraste de 37 pares, textos con estilo, altura unica de boton; enlazado a variables existentes de espaciados, radios, margenes moviles y paradas opacas de degradados, sin cambios visuales. Primera escritura real en Figma con la skill.
- **Salió bien:** Aplicar solo lo invisible y separar aparte lo que cambia la logica, con opciones, evito cambios de mas; el dueño eligio no crear capa semantica hasta tener los tokens del cliente. La comparacion pixel a pixel antes y despues de las plantillas confirmo que no hubo cambio visual.
- **Salió mal / incidencia:** La referencia de Figma pide mostrar antes de escribir y los enlaces invisibles se aplicaron sin vista previa. No se comprobo contraste sobre fotos. Incidencia: Enlazar una variable opaca a una parada transparente de degradado se evito por riesgo de volverla opaca (no probado).
- **Regla candidata:** En un kit sin codigo, no crear capa semantica ni renombrar propiedades hasta conocer los nombres de los tokens del cliente.
- **Herramientas:** Claude Code, Figma MCP use_figma, contraste.py

### 2026-12-14 · caso-ds-03 · guille

- **Qué se hizo:** Menu de escritorio y movil y pie de pagina de un sitio real adaptados al UI kit en Figma, con desplegables prototipados como componente interactivo. Aprobado por el dueño.
- **Salió bien:** Recorrer el sitio publico con un navegador automatizado, pasando el cursor y abriendo cada desplegable, antes de dibujar; un componente con un estado por panel para prototipar.
- **Salió mal / incidencia:** Adapte el menu a fondo claro siguiendo la guia y el dueño lo queria oscuro como el sitio; los velos salieron solidos porque la opacidad del relleno enlazado a variable se ignora. Incidencia: En el plugin de Figma, la opacidad de un relleno enlazado a variable no se aplica: ponerla en la capa.
- **Regla candidata:** Cuando el dueño pide usar el menu de un sitio existente, confirmar si conserva el tema claro u oscuro del sitio o sigue la guia.
- **Herramientas:** Claude Code, Figma MCP, Playwright

### 2026-12-27 · caso-ds-01 · guille

- **Qué se hizo:** Kit del diseño publicado (perfil website, gobierno individual): 18 modulos con estados y capa para IA generados desde el codigo, 11 contratos minimos sin aprobar, QA y correccion en local de foco, hover y presionado. Las incoherencias quedaron como 9 decisiones con opciones, sin cambiar lo actual.
- **Salió bien:** Forzar los estados con clases dentro de la vista previa permitio verlos juntos; medir estilos computados antes y despues por tipo de control encontro fallos que las capturas no mostraban; comparar la biblioteca con la pagina real destapo dos fallos propios del kit.
- **Salió mal / incidencia:** La pagina de la biblioteca tomaba ejemplos de una pagina borrador sin publicar; se cambiaron por paginas publicadas. La biblioteca anterior seguia en linea describiendo el diseño viejo. Incidencia: extraer_modulo.py pone cada hijo en su linea y mete un espacio entre un enlace y la puntuacion que le sigue, tambien en el HTML que se copia; se corrigio desde el generador del proyecto, no en el script. La biblioteca generada no trae JSON-LD y un linter SEO que lo exige en toda pagina falla.
- **Regla candidata:** Los ejemplos de una biblioteca publica salen solo de paginas publicadas: comprobar que cada pagina de origen responde en vivo.
- **Herramientas:** Claude Code, generar_biblioteca.py, extraer_modulo.py, validar_contrato.py, contraste.py, vocabulario_check.py, Playwright

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
| La entrega de documentacion de un sistema es una carpeta con logo del cliente y capa para IA (sistema.json, llms.txt, AGENTS.md), no solo una pagina | caso-ds-01 | candidata |
| En website con código existente: generar tokens.md con script y validar nombres de clase de cada contrato contra el CSS real antes de darlo por escrito. | caso-ds-02 | candidata |
| En un kit sin codigo, no crear capa semantica ni renombrar propiedades hasta conocer los nombres de los tokens del cliente. | caso-ds-03 | candidata |
| Cuando el dueño pide usar el menu de un sitio existente, confirmar si conserva el tema claro u oscuro del sitio o sigue la guia. | caso-ds-03 | candidata |
| Los ejemplos de una biblioteca publica salen solo de paginas publicadas: comprobar que cada pagina de origen responde en vivo. | caso-ds-01 | candidata |
