# HANDOFF — direct-visual-design

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`. Historial de cambios → `CHANGELOG.md`.

## 1. Qué es y cuándo se usa

`direct-visual-design` es la **skill principal y orquestadora de todo trabajo de diseño** (decisión del mantenedor, 2026-10-09): clasifica el encargo (gráfico / UI-UX / híbrido), analiza referencias, fija la dirección, hace el QA y decide qué skill secundaria cargar (normalmente una, como mucho dos). Las skills hermanas de este repo que ella llama son `canva-design` (todo lo que viva en Canva), `design-illustrator` (todo lo que termine en Illustrator), `web-go-high-level-ia` (webs hechas en el constructor de IA de GoHighLevel) y, como apoyo por porción, `rea-reverse-engineer` (entender cómo está hecha una referencia). La llaman otras skills de diseño solo a través de su tabla de enrutamiento (`SKILL.md`, sección "Skill principal y skills secundarias").

Contenido de la carpeta:

| Ruta | Contenido |
|---|---|
| `SKILL.md`, `agents/`, `assets/`, `references/`, `scripts/` | Núcleo de la skill (24 archivos + este protocolo) |
| `conocimiento/` | Reglas del método HTML→Figma, análisis medido de 2 ejemplos, checklist QA "listo para Figma", lecciones técnicas de `use_figma` |
| `ejemplos/` | Ficha de los ejemplos aprobados (las capturas contienen marcas de clientes y no se suben al repo) |
| `memoria/` | `preferencias-generales-aprobadas.md`, `inbox-aprendizajes.md` |
| `proyectos/` | `INDICE.md` (memorias de marca, solo códigos de caso), `caso-landing-industrial-01.md`, plantilla |

**Método HTML→Figma (resumen).** Aprobado como método general el 2026-10-09: primero HTML → aprobación → Figma · 1920 × Hug · 240 px laterales · **80/80 en secciones de contenido** (menú/header y footer exentos; hero exento pendiente de confirmar) · todo espaciado múltiplo de 4 (8/16/24/32/40/80/120) · secciones Fill × Hug · sin clip salvo carruseles o necesidad real · estilos/componentes del Figma del proyecto, preguntar antes de inventar, crear en Figma solo los que falten · imágenes exportadas de/colocadas en Figma. Detalle: `references/html-to-figma-method.md`; checklist: `conocimiento/03-checklist-qa-listo-para-figma.md`; validador: `python -I scripts/validate_figma_ready.py <html|css|carpeta> [--render]`.

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh`); no se copia a mano. El instalador enlaza `~/.claude/skills/direct-visual-design` al clon, así `git pull` actualiza la skill instalada. Frontmatter de `SKILL.md`: YAML válido, `name` + `description` de 887 caracteres (< 1024).
- Dependencias externas: Python 3.10+ (`python -I` para los scripts); `validate_figma_ready.py` en modo `--render` necesita Playwright + Google Chrome instalado; PIL para las hojas de contacto. Las skills secundarias que cite la tabla de enrutamiento son opcionales: se usan si existen en el equipo.
- Servidor MCP oficial de Figma: necesario solo para escribir/leer Figma (`use_figma`, `get_design_context`). El plugin de Figma pide OAuth; no hay credenciales en esta skill.
- Los respaldos previos (`_respaldo/`, versiones antiguas, zips) **no se suben** al repo; siguen en el PC del mantenedor.
- Tras editar la skill: abrir una rama `aporte/<alias>/<tema>` y PR (ver `CONTRIBUTING.md`); no hay copias que sincronizar a mano.
- Portabilidad: `scripts/export_portable.py` exporta el núcleo + adaptadores (`assets/platform-adapters/`) a un proyecto para usarlo desde Claude Code, Gemini CLI u otros agentes; no exporta `conocimiento/`, `memoria/` ni `proyectos/`.

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-10-09 | `direct-visual-design` es la skill **principal y orquestadora** de diseño; las demás son secundarias y solo se cargan vía su tabla de enrutamiento (si una secundaria contradice el método, gana el método; las precondiciones de herramienta no se saltan; si el usuario nombra una skill, se usa directamente) | Guillermo Quintero | Evitar que varias skills de diseño compitan entre sí |
| 2026-10-09 | Método de entrega HTML→Figma (1920 / 240 / 80, múltiplos de 4, Fill/Hug, estilos del Figma del proyecto) es **regla general** | Guillermo Quintero | Es su forma de trabajar ("reglas de mi método, generales") |
| 2026-10-09 | 80/80 aplica a secciones de contenido; header/menú y footer exentos; hero exento **por confirmar** | Guillermo Quintero | Precisión del mismo día; el hero sigue pendiente |
| 2026-10-09 | 7 aprendizajes de los ejemplos promovidos a preferencia general: `gap`/`padding` en vez de `margin`; px enteros; reset de padding de `button`; un acento sin sombras (superficie + borde 1 px); secuencia de landing (hero → prueba cuantitativa → diferenciador → prueba cualitativa → caminos/CTA → contenido → FAQ → cierre); escala de radios ≤ 6; revelado fade + translateY 16–24 px ~400 ms con reduced-motion | Guillermo Quintero | Aprobados explícitamente |
| 2026-10-09 | Memoria de marca: criterio conservador, una sola fuente por marca (las notas que vivían en Obsidian se resumieron en `references/personal-design-profile.md` y se indexan en `proyectos/INDICE.md` por código) | Guillermo Quintero | No tener dos fuentes que diverjan |
| 2026-10-09 | `canva-design` es sub-skill propia y OBLIGATORIA para todo trabajo en Canva (proceso completo; manda sobre otras secundarias) | Guillermo Quintero | Caso `caso-diplomas-01` ("quedó muy bien") |
| 2026-10-11 | `design-illustrator` es sub-skill propia y OBLIGATORIA para todo trabajo en Illustrator; `adobe-suite` queda como referencia de API | Guillermo Quintero | Caso `caso-manual-marca-01` |
| 2026-10-13 | `web-go-high-level-ia` es sub-skill propia y OBLIGATORIA para webs hechas en el constructor de IA de GoHighLevel (también sub-skill de `seo-content-system`) | Guillermo Quintero | Caso `caso-web-universidad-01` |
| 2026-10-15 | `rea-reverse-engineer` se llama **por porción, no entera**, para entender referencias y benchmarks; si la referencia se entiende a simple vista, no se llama | Guillermo Quintero | "Entender, no copiar" |
| 2026-10-16 | La memoria primaria pasa al repo (HANDOFF/HANDSHAKE + `memoria/` + `proyectos/`); Obsidian queda como capa opcional (`~/.gui-skills/config.json`) | Guillermo Quintero | Poder compartir la skill con otras personas |
| 2026-12-26 | El lenguaje v2 en movimiento (objeto protagonista continuo, 3D y vidrio, degradados con grano, movimiento desde el primer fotograma) y los 12 principios de animación son **preferencia general aprobada**; el detalle técnico vive en `video-editing-ai-agent` y aquí solo se enlaza | Guille («ahora si queda como un prooooo»; «los 12 fundamentos quedaron geniales») | Una sola fuente por tema, sin duplicar recetas |

**Caso `caso-landing-industrial-01`** (solo proyecto, no es regla general; detalle en `proyectos/caso-landing-industrial-01.md`): footer de la página agrupadora en **HTML real, sin la imagen**; las imágenes de un bloque de UI aportadas por el usuario son **referencia visual, no entregable**; paint style `Surface` `#F1F1F1` creado en su Figma (dato del coordinador, no comprobado por esta skill); **fills duplicados** en ese Figma: `primary`, `Secondary`, `Primary 2`, `Typography`, `grayscale#5` ×2.

## 4. Registro de trabajos

> Una entrada por trabajo terminado o implementado y aprobado. Solo se agregan entradas al final; las
> correcciones van como entrada nueva. Casos solo con código `caso-<tipo>-<NN>`. Formato:
> `templates/entrada-de-trabajo.md`. Se escribe con `tools/log_job.py`.

<!-- registro:inicio -->
### 2026-10-09 · caso-home-01 · guille

- **Qué se hizo:** Se estudiaron dos sitios aprobados (una landing agrupadora de servicios B2B y la home de un sitio de marca agroalimentaria premium): lectura del CSS/marcado, render 1920 × 1080 con Playwright + Chrome, medición de valores computados y captura de página completa. De ahí salieron `conocimiento/02-analisis-ejemplos.md`, `references/web-patterns-from-examples.md`, el método HTML→Figma como regla general y el validador `scripts/validate_figma_ready.py` (modo estático y `--render`).
- **Salió bien:** El validador probado con ambos ejemplos separó con claridad lo que cumple el método (tokens en múltiplos de 4: 0 errores en 551 declaraciones en el sitio con tokens) de lo que no (52 % de valores computados fuera de múltiplos de 4 en la landing densa); 7 aprendizajes pasaron a preferencia general con aprobación explícita.
- **Salió mal / incidencia:** La landing mezclaba estilos inline y overrides con `!important` que impiden mapear estilos a Figma; el único hallazgo del sitio con tokens fue el padding por defecto de `<button>` (1 px / 6 px) y un bloque del carrusel desalineado a x = 160. Las capturas contienen marcas de clientes y quedaron fuera del repo.
- **Regla candidata:** Marcar los efectos que Figma no puede representar (máscaras complejas, `mix-blend`, efectos dependientes del cursor) como "solo web" en el handoff del HTML.
- **Herramientas:** Python 3 (`-I`), Playwright + Google Chrome instalado, servidor estático local, PIL

### 2026-10-09 · caso-landing-industrial-01 · guille

- **Qué se hizo:** Se pasó a Figma la página agrupadora aprobada en HTML (9 secciones, 573 nodos) con `use_figma`, usando los styles y componentes del archivo del proyecto; el footer se construyó en HTML real sin usar la imagen aportada y las imágenes del bloque de UI se trataron como referencia visual.
- **Salió bien:** Las 13 lecciones técnicas de `use_figma` (inspeccionar styles con sus IDs antes de construir, `createAutoLayout` con `fills = []` y `clipsContent = false`, orden crear → `appendChild` → `layoutSizing`, imágenes vía `upload_assets` y no `createImageAsync`, auditoría final por script) quedaron en `conocimiento/figma-use-lecciones-tecnicas.md` y sirven para cualquier proyecto del método.
- **Salió mal / incidencia:** El archivo Figma tenía fills duplicados con el mismo nombre (hubo que usar los styles que ya usaban los nodos); un style de gradiente se vio distinto al aplicarlo a nodos nuevos; los scripts de `use_figma` no son idempotentes y, si fallaban a medias, había que borrar lo creado antes de reintentar. Quedó sin decidir cuál fill duplicado es el canónico.
- **Regla candidata:** Antes de crear un style en Figma, comprobar si ya existe uno equivalente (los archivos pueden tener duplicados) y preguntar cuál es el canónico.
- **Herramientas:** MCP oficial de Figma (`use_figma`, `get_screenshot`, `upload_assets`), skill `figma:figma-use`

### 2026-10-17 · caso-landing-planes-01 · guille

- **Qué se hizo:** Página de venta de planes mensuales de contenido con IA para la marca personal del mantenedor, en HTML sin Figma (ruta UI/UX): hero con una parrilla simulada como visual del producto, diferenciador, 4 pasos, 3 planes con selector de moneda (local / USD, con parámetro de URL para la pauta), plan para agencias con tabla de descuento por volumen, sección 'sin letra pequeña', FAQ y cierre con muestra gratis. Marca tomada de la web anterior (Poppins, un solo acento verde, oscuro).
- **Salió bien:** Aprobada en la primera versión. La parrilla simulada mostró el producto sin fotos ni imágenes de IA, coherente con la promesa de 'que no parezca hecho con IA'. El QA con Playwright + Chrome a 1440 y 390 px detectó y permitió corregir problemas antes de entregar; el selector de moneda y el parámetro ?moneda=usd quedaron probados.
- **Salió mal / incidencia:** En móvil, la columna del hero desbordaba por un hijo de grid sin min-width: 0 (se corrigió con minmax(0,1fr)). Un caption de tabla con display inline-flex se renderizó debajo de la cabecera. La vista previa file:// del panel del navegador no cargaba assets relativos: hubo que servir la carpeta con un servidor local. Incidencia: Un <caption> con display:flex/inline-flex se desplaza fuera de su posición; usar un párrafo antes de la tabla.
- **Regla candidata:** En grids de 2 columnas que colapsan a 1 en móvil, declarar grid-template-columns: minmax(0,1fr) y min-width: 0 en los hijos para evitar desborde horizontal.
- **Herramientas:** Python 3 (-I), Playwright + Google Chrome, PIL, servidor http.server local, panel de navegador de Claude Code

### 2026-10-19 · caso-redes-01 · guille

- **Qué se hizo:** Correccion de 3 piezas de redes tras feedback del cliente: carrusel con antes/despues confuso pasa a 'trabajo hecho' (una foto por lamina, se quita la lamina que repetia foto); historia de 3 laminas pasa a 1 sola con titular nuevo; antes/despues de canopy dividido en 2 laminas. Script reproducible, laminas viejas respaldadas, captions y copy sincronizados, pagina de revision en el navegador.
- **Salió bien:** Se miraron las laminas renderizadas antes de aprobar; se detecto que la foto elegida contradecia el titular (panel apagado) y se cambio por otra con zoom; los respaldos evitaron borrar nada.
- **Salió mal / incidencia:** El conector de Sheets perdio acceso a mitad de sesion (Document not found); la edicion del Sheet se delego a Codex por prompt.
- **Regla candidata:** Si un antes/despues no se entiende (mismo encuadre o dos objetos distintos), usar una sola foto 'trabajo hecho'; validar que el titular no contradiga lo que muestra la foto.
- **Herramientas:** no indicadas

### 2026-10-20 · caso-web-universidad-02 · guille

- **Qué se hizo:** Cuatro pÃ¡ginas web de una universidad (facultad interna, estudiantes y ajustes de la pÃ¡gina institucional) hechas primero en HTML 1920/240/80, aprobadas y montadas en Figma con auto-layout Fill/Hug, text/color styles y componentes del UI kit. Incluye filtro de programas, carrusel de docentes, acordeones, pestaÃ±as con sus estados como mini secciones, y dos rondas de cambios del cliente (mÃ³dulos mÃ¡s cortos con CTA, texto oficial, fotos de stock).
- **Salió bien:** El flujo extractor DOMâ†’spec + constructor use_figma permitiÃ³ reconstruir solo las secciones cambiadas sin tocar los ajustes manuales del usuario (carrusel, componente de pestaÃ±as). Crear text styles nuevos con aprobaciÃ³n (etiqueta mayÃºsculas, lead, tÃ­tulo de card) mantuvo interlineado y tracking del HTML aprobado. Inspeccionar el Figma antes de actualizar evitÃ³ pisar su trabajo. Las pestaÃ±as se entregan como estados en mini secciones para que el usuario arme el componente.
- **Salió mal / incidencia:** Al generar variantes de estado de las pestaÃ±as con una sustituciÃ³n de texto sobre el HTML se invirtiÃ³ tambiÃ©n el selector CSS y las pestaÃ±as salieron al revÃ©s (se detectÃ³ en la revisiÃ³n del spec). Las fotos de stock se subieron sin recortar y hubo que subirlas de nuevo ya recortadas, porque Figma no respeta object-position. Un lector de pÃ¡ginas con resumen no devuelve textos literales: hubo que descargar el HTML crudo. Incidencia: Un details cerrado con display:flex en su hijo se extrae como visible y genera una respuesta abierta de mÃ¡s en el spec. Un fondo de imagen con object-position debe recortarse a su caja (2x) antes de subirlo a Figma. La licencia Free de stock exige atribuciÃ³n antes de publicar.
- **Regla candidata:** Antes de actualizar un Figma que el usuario ya editÃ³, leer su estructura y preservar sus componentes y variaciones; recortar las imÃ¡genes al encuadre exacto antes de subirlas; generar los estados de una interfaz con atributos, nunca con reemplazos globales de texto.
- **Herramientas:** Figma Plugin API vÃ­a MCP, Playwright, Pillow, stock de Magnific

### 2026-10-22 · caso-marca-estudio-01 · guille

- **Qué se hizo:** Rediseño de 3 páginas de servicio con mucho contenido tabular: pestañas solo donde el contenido es paralelo (caminos, categorías de precio, grupos de piezas), comparativa siempre visible, ritmo de fondos y cierre (FAQ + tarjeta CTA clara dentro de la última sección oscura) tomados de las correcciones manuales del usuario en Figma; HTML aprobado y luego montado en Figma con 3 componentes nuevos (Tab, Path Tab, CTA Card Light) y frames de estados de pestañas.
- **Salió bien:** Leer primero las correcciones manuales del usuario en Figma (fills y estructura por sección) dio el ritmo exacto a replicar; clonar el frame v2 y reestructurar reutilizando nodos (checklists, FAQ, matriz, notas) conservó estilos e instancias; diff de palabras confirmó paridad de textos; documentar los paneles no activos en un frame 'Tab states' evita perder contenido en Figma.
- **Salió mal / incidencia:** Usé el id del frame del kit en vez del del component set y el script se revirtió; al pasar una sección vertical a horizontal el frame queda en HUG y desborda: hay que volver a poner FILL; clonar check items de una tarjeta oscura arrastró el texto claro sobre fondo claro.
- **Regla candidata:** En páginas con mucho contenido tabular, usar pestañas solo para contenido paralelo y dejar visible la comparativa; documentar en Figma los estados de pestañas en un frame aparte.
- **Herramientas:** Figma MCP use_figma/upload_assets/get_screenshot, Playwright+Brave

### 2026-10-22 · caso-marca-estudio-01 · guille

- **Qué se hizo:** Sincronización Figma→HTML: el usuario corrigió a mano 5 páginas en Figma y se trasladaron al HTML (estructura, fondos, CTA clara dentro de la última sección, hero sin collage con marquee, chips con icono, formulario en el hero) con diff de textos para reportar cada cambio de copy.
- **Salió bien:** Inventariar Figma por sección (fills, padding, hijos) y exportar todos los textos visibles permitió un diff exacto contra el HTML; un script de reemplazos anclados con respaldo y verificación de balance de etiquetas evitó romper el marcado; alturas finales a ±1–4 % de Figma.
- **Salió mal / incidencia:** Un helper de corte encontraba el cierre dentro del propio ancla y se tragó una sección; hay que buscar el final después del inicio y validar con conteo de etiquetas.
- **Regla candidata:** Cuando el usuario corrige a mano en Figma, tratar Figma como fuente: diff de textos visibles Figma↔HTML y reportar explícitamente los cambios de copy y de campos de formulario.
- **Herramientas:** no indicadas

### 2026-10-24 · caso-carrusel-01 · guille

- **Qué se hizo:** Dirección visual de un carrusel de comunicado de marca desde 5 referencias del usuario: gris muy claro con cuadrícula sutil, jerarquía Light + ExtraBold + serif cursiva, píldoras rojas, stickers pop-art B/N con trama de puntos y sombra dura de color, contador de láminas.
- **Salió bien:** Reparto del texto por ideas (3 y 6 láminas) con una imagen distinta por lámina; versión de 6 con más aire; marcador visible para el texto cortado del cliente en lugar de inventar el final.
- **Salió mal / incidencia:** nada relevante
- **Regla candidata:** Preferencia del usuario: las imágenes no se repiten entre láminas de un mismo carrusel (confirmar con más casos antes de volverla regla).
- **Herramientas:** OpenCV, PIL, stock Magnific

### 2026-10-27 · caso-ds-01 · guille

- **Qué se hizo:** Se anadio la fila de ruteo hacia design-system-ia y se aplico el flujo de direccion de diseno a la biblioteca de modulos de un sistema de diseno (menu lateral, logo del cliente, referente visual, QA accesible)
- **Salió bien:** Clasificar el trabajo como UI/UX y tomar la marca del cliente (logo, acento, tipografia) hizo la pagina coherente con el sitio
- **Salió mal / incidencia:** Nada relevante
- **Regla candidata:** ninguna
- **Herramientas:** Claude Code

### 2026-10-31 · banco-pruebas-logo-vector · guille

- **Qué se hizo:** Tabla de enrutamiento: nueva fila y regla obligatoria para design-logo-vector (logos y vectorizado); ckm:design queda solo para conceptos visuales.
- **Salió bien:** Integración sin tocar el método HTML→Figma.
- **Salió mal / incidencia:** nada relevante
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-11-02 · caso-video-blog-01 · guille

- **Qué se hizo:** Lenguaje visual v2 (degradados, vidrio, recortes, titulares ligeros con la palabra clave en color, sin subrayado) a partir de 7 referencias del usuario, aplicado a 2 carruseles de redes (16 laminas) y a un video de 31 pantallas; portada 3D en vez de una persona con gesto negativo
- **Salió bien:** El usuario eligio la v2 y aprobo el video; analisis de referencias con mantener/adaptar/evitar; contraste resuelto (acento lima solo sobre oscuro)
- **Salió mal / incidencia:** La primera portada del viernes usaba una persona con gesto de preocupacion: el usuario la rechazo (pidio objeto 3D); el recorte de una foto con pantalla blanca salio translucido y se uso un recorte en recuadro
- **Regla candidata:** Sin personas con gesto negativo en piezas de marca: objeto 3D, ilustracion o gesto neutro o positivo
- **Herramientas:** HTML+Playwright, rembg, generacion de imagen con IA, hyperframes

### 2026-11-03 · caso-video-blog-01 · guille

- **Qué se hizo:** Diseno v2 aplicado al formato vertical 1080x1920: degradados con paleta negro/lima/blanco, tarjetas de vidrio, titulares Poppins Light con palabra clave en ExtraBold de color sin subrayado, recortes y objeto 3D; subtitulos en pastilla fuera de las zonas de interfaz de Instagram. Aprobado por el usuario.
- **Salió bien:** El mismo sistema visual del video horizontal funciono en vertical con ajustes de tamano (titulo 106 px, ancho 600 px); sin personas con expresion negativa, con boceto recortado y objeto 3D
- **Salió mal / incidencia:** Las composiciones verticales con muchas capas necesitaron varias pasadas de posicion para evitar solapes (objeto 3D sobre el titulo, sellos contra avisos) Incidencia: nada relevante
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-11-03 · caso-web-sobre-mi-01 · guille

- **Qué se hizo:** Galería de 25 certificados y diplomas en la página Sobre mí de un sitio Astro: miniatura + ficha agrupadas por tema (UX/UI y web, marketing, branding, IA, comunicación visual, eventos), ampliación en dialog nativo con cierre por Esc, tarjetas compactas en móvil. Imágenes preparadas con un script (PDF a imagen a 130 dpi, WebP 1600 px + miniatura) y publicación por olas con SHA-256 verificado y QA con la CSP real.
- **Salió bien:** Antes de publicar se revisaron uno por uno los certificados y se tapó el número de documento de identidad en 4 imágenes (relleno con el color del fondo, caja comprobada en recorte); los datos de cada ficha (fecha, horas, vigencia) se copiaron del propio certificado y las certificaciones vencidas se muestran con su vigencia real; los estilos viajaron en un CSS aparte para no arrastrar cambios ajenos del CSS global.
- **Salió mal / incidencia:** La miniatura salía muy alta porque el atributo height de la imagen anulaba el aspect-ratio del CSS (se corrigió con height:auto); el script de subida tardó más de 10 min por abrir 4 conexiones SSH por archivo y hubo que reescribirlo para omitir lo ya subido. Incidencia: El texto de los PDF escaneados está vacío (son imágenes): una búsqueda por texto no encuentra el número de documento; hay que mirar cada certificado.
- **Regla candidata:** Antes de publicar certificados o diplomas escaneados, revisar visualmente cada uno y tapar en la imagen cualquier número de documento de identidad; no confiar en la extracción de texto del PDF.
- **Herramientas:** PyMuPDF, Pillow, Astro, Playwright

### 2026-11-05 · caso-landing-evento-01 · guille

- **Qué se hizo:** Re-skin de una landing de evento del sistema azul corporativo de la constructora a la identidad calida del proyecto (verde naturaleza, naranja sol, dorado, crema), conservando estructura, textos y clases para no romper el handoff a WordPress. Hero con resplandor de sol, badge dorado, eyebrows, elevacion en cards. QA: sin desbordes 360-1440, responsive, contrastes verificados. Entrega en ZIP solo con archivos referenciados.
- **Salió bien:** Mapear roles del sistema a los colores reales del proyecto (no los de la marca madre) le dio coherencia inmediata. Verificar contraste con JS computado detecto el problema del CTA antes de entregar. Excluir del ZIP los assets no referenciados dejo una entrega limpia (12 archivos, 680 KB).
- **Salió mal / incidencia:** El panel de vista previa cacheaba styles.css: hubo que forzar el reemplazo del <link> con un parametro de version para ver cada cambio; los getComputedStyle leidos justo tras el swap salian stale una iteracion.
- **Regla candidata:** Los naranjas de marca brillantes rara vez pasan AA con texto blanco en botones (~2.5:1). Para CTA con texto usar una variante mas profunda/terracota (reposo >=4.5:1) y reservar el naranja brillante a acentos sin texto; validar con contraste computado, no a ojo.
- **Herramientas:** no indicadas

### 2026-11-05 · caso-landing-inversion-01 · guille

- **Qué se hizo:** Rediseño de una landing HTML a la paleta de una marca hermana (marino, acero, blancos y grises), todo en una sola sans-serif, logo rehecho en esa sans con el filete más grueso y fotos en blanco y negro; publicada con URLs de imagen versionadas.
- **Salió bien:** Estructura copiada de la referencia (página blanca, sección en niebla, bloque de contacto en marino) y gris de texto con contraste AA calculado; verificación en escritorio y móvil, md5 local vs servidor.
- **Salió mal / incidencia:** La primera lectura de «que tenga los colores de la otra web» fue un fondo marino oscuro y se publicó así; el cliente quería la proporción de blancos y grises de la referencia y hubo que republicar el mismo día. Incidencia: Se publicó antes de confirmar que la referencia era la proporción de blanco/gris y no solo los colores de marca.
- **Regla candidata:** Cuando el cliente pide copiar los colores de otra web suya, mirar la referencia renderizada y reproducir su proporción de fondo/acento (no solo los hex); confirmar con una captura antes de publicar.
- **Herramientas:** Python, PIL, fontTools, Playwright, navegador del panel

### 2026-11-05 · caso-web-hotel-01 · guille

- **Qué se hizo:** Home de escritorio ya montada en Figma (Auto Layout vertical, 1920 fijo y alto Hug, 11 secciones Fill, ritmo 80/80, header/hero/footer exentos) acomodada al método HTML->Figma: padding lateral 120 -> 240 en las 11 secciones (ancho útil 1440). Después, a petición del usuario, las dos bandas full-bleed (hero y banda de vídeo) llevadas de 1440 a 1920 (imagen y overlay), conservando el degradado del hero anclado a la izquierda.
- **Salió bien:** Diagnóstico de solo lectura antes de tocar: el frame ya cumplía casi todo el método, así que bastó un cambio de un valor. Como cards y filas eran Fill, el contenido reflowó solo a 1440 sin desbordes. Verificado con capturas antes y después.
- **Salió mal / incidencia:** Un defecto preexistente (imágenes full-bleed a 1440 en un lienzo de 1920) solo se vio en la captura posterior al cambio de padding, no en el diagnóstico por metadatos, porque el ancho de las imágenes no formaba parte de lo que se consultó. Incidencia: Con padding 240 las imágenes de fondo a 1440 dejaban una franja vacía a la derecha y la barra de reservas / las cifras flotaban sobre el fondo de página.
- **Regla candidata:** Al acomodar un Figma existente al método, comprobar también el ancho de los rellenos full-bleed (imagen y overlay): deben ir a 1920 aunque el contenido respete el padding de 240. Un solo caso: sigue como candidata.
- **Herramientas:** Figma MCP (use_figma, get_metadata, get_screenshot) con figma-use y figma-generate-design

### 2026-11-05 · caso-web-hotel-01 · guille

- **Qué se hizo:** QA de la home de escritorio ya montada en Figma contra el checklist listo-para-Figma: auditoría de solo lectura de 347 nodos (retícula, espaciado x4 y 80/80, Auto Layout, clip, estilos, imágenes, contraste AA) más captura de cada sección. Arreglos aplicados con OK del usuario: imagen y overlay de las cards de experiencias con constraint Stretch (378 -> ancho de la card); mapa a Fill; alineación de precio y botón en una fila de 3 cards dejando la más alta en Hug; gaps de 2 -> 4; clip solo en las 9 cards (de 141 frames a 9); estilo de color nuevo para texto cobre oscuro (4,64:1 sobre el fondo más oscuro, 0 fallos en 155 textos medidos); banda de vídeo a 80/80 con alto Hug (640 -> 543), fondo ajustado.
- **Salió bien:** Diagnosticar antes de tocar y medir después de cada cambio detectó dos fallos que una captura no mostraba bien. Se compararon estilos existentes antes de crear uno: el cobre ya existente daba 4,41:1 sobre el fondo oscuro (a 0,09 de AA) y se creó uno propio sin pisar el de los botones.
- **Salió mal / incidencia:** El primer intento de alinear los botones de las cards falló: con las 3 cards en Fill la fila no toma la altura de la más alta (quedó en 507 y el botón de la card 2 sobresalía 12 px). Lo destapó la medición de distancia al borde inferior, no la captura; hizo falta un segundo intento. Quedan sin medir los 21 textos sobre imagen y sin crear componentes (0 instancias, 15 botones y 9 cards sueltos). Incidencia: Los rectángulos de fondo con posición absoluta y constraint MIN no siguen a su contenedor al cambiar el padding: dejaron una franja vacía en las cards de experiencias y el texto se salía de la imagen.
- **Regla candidata:** En rectángulos absolutos de fondo (imagen y overlay) usar constraints Stretch desde el principio. En una fila de cards con alturas de contenido desiguales, dejar la más alta en Hug y el resto en Fill; con todas en Fill la fila no se ajusta. Mismo caso que la candidata anterior de full-bleed: siguen siendo candidatas hasta un segundo caso.
- **Herramientas:** Figma MCP (use_figma, get_screenshot) con figma-use y figma-generate-design

### 2026-11-06 · caso-migracion-01 · guille

- **Qué se hizo:** Tarjeta de marca Open Graph de 1200 por 630 para una marca tecnológica de trading: logo oficial sin retocar, tipografía de marca, verde del logo, ilustración ya publicada recortada sin su banda negra y degradado de lectura. Texto solo descriptivo (qué es y plataformas), sin cifras ni promesas por ser YMYL. Se mostró al usuario y se subió tras su aprobación.
- **Salió bien:** Dos iteraciones guiadas por mirar la imagen: reducir el logo y el titular, y alejar la ilustración, abrieron un margen de más de 20 px entre texto y dispositivo. Se comprobó contraste (18:1, 13:1 y 10:1) y legibilidad a 500 y 300 px.
- **Salió mal / incidencia:** La primera versión dejaba el último carácter del titular pegado al arte y el logo tocando el dispositivo. La carpeta de tipografías con acento no se abría por la normalización del nombre en el sistema de archivos: se resolvió listando el directorio. Incidencia: nada relevante
- **Regla candidata:** Ninguna
- **Herramientas:** Python con Pillow (supermuestreo 2x), Montserrat estática, lectura visual de la imagen

### 2026-11-14 · caso-presupuesto-01 · guille

- **Qué se hizo:** Presupuesto comercial por fases (sitio web, SEO y redes) como PDF A4 de 3 páginas, diseñado en HTML con la identidad del sitio de Guille (Poppins, tinta casi negra, acento lima solo en barras e insignias) y exportado con Chrome. Estructura: datos y validez, resumen de fases con plazo/pago/valor, detalle por fase, calendario de 6 meses, forma de pago, notas y cómo aceptar.
- **Salió bien:** Aprobado por el usuario a la primera revisión. Se midió que no hubiera desbordes por página (alto del contenido vs. pie), se comprobó que las cifras y fechas estuvieran en el texto del PDF y que solo se incrustara la fuente de marca. Mover el calendario a la página 2 equilibró las páginas.
- **Salió mal / incidencia:** El primer render dejó la página 1 pisando el pie (hubo que acortar subtítulos y márgenes) y el símbolo ≈ cayó a una fuente de reserva (se reemplazó por texto). Los supuestos de alcance (plazos, inglés aparte, aceptación) se dieron por escrito para aprobarlos antes de enviar.
- **Regla candidata:** En documentos comerciales: medir el desborde de cada página por código antes de exportar y evitar símbolos fuera del subconjunto latino de la fuente de marca. Candidata: falta un segundo caso.
- **Herramientas:** HTML+CSS, Playwright con Chrome, PyMuPDF para verificar fuentes y texto

### 2026-11-18 · caso-cv-01 · guille

- **Qué se hizo:** Currículum personal en PDF A4 de 2 páginas para reclutadores, con la identidad del sitio del propio diseñador (cabecera oscura, acento lima, Poppins, monograma, foto). Contenido tomado del perfil de LinkedIn vigente, notas del proyecto y el sitio; sin métricas inventadas. Texto real, secciones estándar para ATS, enlaces clicables, fuentes incrustadas. Un ajuste pedido por el usuario (herramientas Adobe agrupadas como «Suite de Adobe») y QA visual a 150 dpi.
- **Salió bien:** Un script de render (HTML a PDF con comprobación de desborde por página) permitió iterar rápido; mover el bloque de recomendaciones a la barra lateral equilibró la página 2; las dos páginas cierran con holgura sobre el pie; se marcaron como pendientes los datos en conflicto entre fuentes en vez de decidirlos.
- **Salió mal / incidencia:** La primera versión desbordó la página 2 al añadir un bloque nuevo y el contacto tenía etiquetas pegadas al dato; se corrigieron antes de entregar. Una etiqueta de contacto inventada (disponibilidad) se detectó en revisión propia y se reemplazó por un dato verificable. Incidencia: El PDF de LinkedIn exportado con acentos se lee mal en consola (solo visualización); el PDF final está bien. Los datos de contacto y fechas difieren entre LinkedIn, el sitio y los diplomas: se anotaron para confirmar.
- **Regla candidata:** En un CV, no escribir ningún dato de contacto o disponibilidad que no esté en una fuente; ante conflicto entre fuentes, usar la del sitio propio y dejarlo marcado para confirmar (1 caso).
- **Herramientas:** HTML+CSS, Playwright/Edge (PDF), PyMuPDF (QA)

### 2026-11-22 · caso-redes-02 · guille

- **Qué se hizo:** Guia PDF de 12 paginas A4 y carrusel de 10 laminas 1080x1350 (JPG para Instagram y PDF documento para LinkedIn) construidos en HTML con la linea grafica del sitio (verde lima sobre negro y blanco, sin fotos ni personas), mas la miniatura de YouTube y las ilustraciones vectoriales de los videos.
- **Salió bien:** Contraste medido (minimo 7,3:1 y 10,3:1 en la lamina regenerada), una idea por lamina, hojas de contacto revisadas antes de entregar. Cambiar una sola lamina no altero las otras nueve (mismo hash).
- **Salió mal / incidencia:** El usuario aprobo el carrusel y despues hubo que regenerar una lamina por una decision de contenido; hay que avisar que aprobar piezas no cubre un cambio posterior.
- **Regla candidata:** ninguna
- **Herramientas:** HTML a PDF e imagen, verificacion de hash por lamina

### 2026-11-23 · caso-carrusel-02 · guille

- **Qué se hizo:** Carrusel de Instagram de 6 láminas 1080x1350 con texto literal del cliente, diseñado en HTML Canva-ready (ejecutor delegado), aprobado y montado en Canva con el flujo B (marcadores grises, update_fill+crop_media, logo en vector con insert_fill); iconos y brushes renovados por regla de variedad del cliente (siluetas negras con borde blanco y sombra roja, pinceladas y tramas generadas por script con semilla).
- **Salió bien:** El flujo B conservó el orden de capas sin layer_element; texto nativo y editable con fuentes de Canva; medición independiente con Pillow sobre la exportación (anclajes exactos a 72/1008 px) y comparación de bandas de texto contra el render del HTML; la compensación vertical funcionó a la primera.
- **Salió mal / incidencia:** Canva bajó los titulares grandes 9-16 px y los textos medianos 2 px respecto al HTML (efecto ya conocido de ~0,1 em); hubo que compensar con position_element y reexportar. Cajas de texto con ancho mayor que el lienzo por white-space:nowrap. Incidencia: Las fotos de stock costaban 40 créditos y quedaban 8: no se pudieron usar; los iconos de stock sí se descargan en SVG sin gastar créditos.
- **Regla candidata:** Tras importar a Canva, compensar top ≈ -0,1 x font-size en titulares Montserrat 800 (101 px: -9/-10; 127 px: -13; 156 px: -16; 116 px: -12) y -1/-2 px en textos de 56-58 px; verificar exportando y comparando bandas de texto con el render del HTML.
- **Herramientas:** Canva MCP (import-design-from-url, upload-asset-from-url, edit-design, export-design), Pillow, hosting temporal con carpeta aleatoria (borrado y 404 comprobado)

### 2026-11-23 · caso-carrusel-02 · guille

- **Qué se hizo:** Rediseño total del carrusel de 6 láminas 1080x1350 tras feedback de la clienta (referente Pinterest: moderno, dinámico, sin cuadrícula): formas onduladas por lámina, óvalos sobre la palabra clave, pegatinas, pie con año en contorno. HTML hecho por un ejecutor, QA de dos pasadas, importado a Canva como diseño nuevo, textos reales editables, logo SVG oficial, verificado por exportación PNG y hosting temporal borrado (404).
- **Salió bien:** Canva reconoció Fraunces al importar. Centrado dentro de 1 px en las 6 láminas. Compensar la posición vertical de los titulares con position_element dejó 0 px de desfase frente al HTML (medido por mejor desplazamiento contra el render).
- **Salió mal / incidencia:** Canva coloca los titulares grandes en Fraunces ultrabold (90-110 px) unos 7-8 px más abajo que Chrome; hubo que compensar a mano. Un ejecutor llegó al límite de uso antes de empezar y se reasignó. Incidencia: Desfase vertical de glifos grandes en Canva frente a Chrome (~0.07-0.08 em).
- **Regla candidata:** Al montar titulares serif ultrabold >=90 px en Canva, subirlos ~0.07-0.08 em tras importar y medir por exportación; verificar el desfase en cada lámina (candidata: falta un segundo caso).
- **Herramientas:** Canva MCP (import-design-from-url, edit-design, export-design), HTML+Pillow, orquestación multicuenta

### 2026-11-30 · caso-reel-03 · guille

- **Qué se hizo:** Capa grafica y QA en dos pasadas de un reel tutorial 9:16 (rotulos de paso, resaltes, subtitulos con palabras clave en dorado, tarjeta CTA) sobre el sistema de diseno de redes del cliente.
- **Salió bien:** el sistema de diseno de redes (tokens, rotulos, panel CTA) se aplico directo al video
- **Salió mal / incidencia:** el QA de v1 se hizo con hoja de contacto, sin ver el video en movimiento ni oirlo
- **Regla candidata:** ninguna
- **Herramientas:** hojas de contacto con ffmpeg

### 2026-12-01 · caso-landing-inversion-01 · guille

- **Qué se hizo:** Entrega de presentacion de 3 propuestas de logo como una hoja vertical de 1080 px por opcion (portada, logotipo, versiones, simbolo, colores, tipografia, aplicaciones, cierre) con muy poco texto, a partir de una referencia visual del usuario; cambio de logo y favicon en la web con el mismo diseno
- **Salió bien:** Hoja sencilla sin agregar contenido nuevo; bloques a todo el ancho con ritmo parejo; mockups ya aprobados reutilizados
- **Salió mal / incidencia:** Primera version con huecos blancos de unos 300 px y bloque de simbolo descentrado; hubo que ajustar el generador y regenerar las 3 hojas
- **Regla candidata:** ninguna
- **Herramientas:** Codex, Chrome headless

### 2026-12-09 · caso-piezas-universidad-02 · guille

- **Qué se hizo:** QA visual de tres formatos de una pieza de webinar derivada de una línea gráfica aprobada.
- **Salió bien:** Sustituir la tarjeta de conferencista por una foto temática en el mismo hueco mantuvo la línea gráfica.
- **Salió mal / incidencia:** Nada relevante más allá de los dos ajustes de composición anotados en canva-design.
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-11 · caso-marca-unas-01 · guille

- **Qué se hizo:** Plantillas de un UI kit de redes para un estudio de uñas, una por una (cartel, buscador, frase 9:16, mosaico de 9), a partir de referencias de Pinterest; ejecutadas por otra cuenta con QA del orquestador.
- **Salió bien:** Construir y mostrar una plantilla a la vez permitió corregir a tiempo. Extender con IA solo el fondo de la foto para 9:16, con la foto original encima, gustó más que las bandas y degradados.
- **Salió mal / incidencia:** La primera versión quedó sin carácter y otra con demasiados elementos. El texto con sombra suave para lograr contraste no gustó; al quitarla, el tema oscuro sin fondo oscuro parejo quedó casi igual al claro.
- **Regla candidata:** Antes de montar texto sobre foto, comprobar que hay zona pareja con contraste suficiente; no resolverlo con sombras. Si la foto no la tiene, pedir o generar fondo, o usar un bloque liso tras preguntar.
- **Herramientas:** no indicadas

### 2026-12-14 · caso-ds-03 · guille

- **Qué se hizo:** UI kit completo en Figma a partir de una guia PDF de diseño web: fundaciones (variables y estilos), documentacion, componentes con estados y plantillas; borrado de estilos anteriores y QA propio mas revision independiente.
- **Salió bien:** La revision independiente encontro lo que el QA propio no vio; anotar los valores de los estilos antes de borrarlos; medir por script textos sin estilo y colores sueltos.
- **Salió mal / incidencia:** El primer QA propio dejo pasar un anillo de foco invisible, un boton antiguo de dos tamaños todavia en uso y plantillas que eran solo texto. Incidencia: Un efecto de sombra con expansion no se dibujaba como anillo de foco; se resolvio con un rectangulo absoluto.
- **Regla candidata:** ninguna
- **Herramientas:** Claude Code, Figma MCP

### 2026-12-14 · caso-ds-03 · guille

- **Qué se hizo:** Ajuste de las plantillas del UI kit en Figma segun las paginas de hero de la guia PDF: anillos con desvanecido por mascara y proporciones medidas en el PDF, heroes redimensionados, clip content desactivado, QA con un segundo modelo y correccion de fotos estiradas. Aprobado por el dueño.
- **Salió bien:** Medir radios y bandas sobre la imagen original del PDF; comprobar con geometria que texto y botones quedan fuera del arco; medir el contraste ocultando el texto y muestreando el fondo real.
- **Salió mal / incidencia:** Al redimensionar marcos con fotos en modo recorte, las fotos quedaron estiradas y no lo detecte yo sino el dueño; los anillos tapaban el texto del hero en la primera version; clip content quedaba activado por defecto en todos los marcos creados. Incidencia: resize() no recalcula imageTransform en modo CROP: hay que comparar la proporcion del recorte con la del marco despues de cada cambio de tamaño.
- **Regla candidata:** En Figma, despues de redimensionar un marco con imagenes, verificar por script que ninguna quede distorsionada.
- **Herramientas:** Claude Code, Figma MCP, PyMuPDF, Pillow

### 2026-12-14 · caso-ds-03 · guille

- **Qué se hizo:** Menu de escritorio y movil y pie de pagina de un sitio real adaptados al UI kit en Figma, con desplegables prototipados como componente interactivo. Aprobado por el dueño.
- **Salió bien:** Recorrer el sitio publico con un navegador automatizado, pasando el cursor y abriendo cada desplegable, antes de dibujar; un componente con un estado por panel para prototipar.
- **Salió mal / incidencia:** Adapte el menu a fondo claro siguiendo la guia y el dueño lo queria oscuro como el sitio; los velos salieron solidos porque la opacidad del relleno enlazado a variable se ignora. Incidencia: En el plugin de Figma, la opacidad de un relleno enlazado a variable no se aplica: ponerla en la capa.
- **Regla candidata:** Cuando el dueño pide usar el menu de un sitio existente, confirmar si conserva el tema claro u oscuro del sitio o sigue la guia.
- **Herramientas:** Claude Code, Figma MCP, Playwright

### 2026-12-22 · caso-mod-equipo-01 · guille

- **Qué se hizo:** Rediseño de un panel de estado de agentes en un motor de extensiones con componentes limitados: una sola pestaña, jerarquía e insignias de estado.
- **Salió bien:** Boceto en texto antes de implementar; color solo para estado, siempre con símbolo y palabra; lo que está en curso primero. La persona usuaria dio el panel por bueno.
- **Salió mal / incidencia:** El ejecutor no pudo ver el panel dibujado; las pruebas revisan la estructura, no el aspecto.
- **Regla candidata:** ninguna
- **Herramientas:** Claude Team CLI, pruebas del motor de extensiones

### 2026-12-26 · banco-pruebas-videos-diseno · guille

- **Qué se hizo:** Se registraron como preferencia aprobada el lenguaje v2 en movimiento (caso-reel-04) y los 12 principios de animación; control de criterio para motion y prueba de silueta para personajes
- **Salió bien:** Enlazar a la skill de video en lugar de copiar cifras deja una sola fuente
- **Salió mal / incidencia:** Los 12 videos son de un solo autor y de personajes: a diseño gráfico y web le aportan poco
- **Regla candidata:** ninguna
- **Herramientas:** Claude Code, ffmpeg, EffectCraft 0.27.0 (CLI)

### 2026-12-26 · banco-pruebas-redes-sociales · guille

- **Qué se hizo:** sección de conexiones con redes, SEO y puerta de calidad
- **Salió bien:** Buscar primero las coincidencias entre skills y pedir una segunda revisión a otra IA encontró conexiones anotadas que no existían
- **Salió mal / incidencia:** Sin probar en un caso real; la puerta de la primera versión dejaba cambiar medios después de aprobar el texto
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-27 · caso-reel-02 · guille

- **Qué se hizo:** Rediseño de las escenas del video: barra de capítulos, una imagen por frase, objeto 3D de continuidad, subtítulos grandes y portada apta para recorte 3:4
- **Salió bien:** El usuario aprobó el conjunto; la hoja antes y después con las decisiones por tomar sirvió para aprobar
- **Salió mal / incidencia:** La versión anterior tenía texto ilegible en teléfono y decoración ajena al tema; la nueva no se vio en un teléfono antes de la aprobación
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

### 2026-12-27 · caso-ds-01 · guille

- **Qué se hizo:** Rediseño oscuro de un sitio propio publicado con aprobación del dueño (opcion A de varias maquetas, textos y precios). Despues el dueño pidio quitar el marco que encajonaba el diseño y se publico la version sin marco: fondos a sangre, 240 px por lado a 1920 (contenido 1440) y 80 px por seccion.
- **Salió bien:** Publicar con respaldo previo, comparacion de hashes y capturas en varios anchos; documentar despues los valores reales en un kit en lugar de rediseñar.
- **Salió mal / incidencia:** El marco se aprobo en maqueta y se retiro ya publicado. El estilo nuevo dejo estados desiguales (foco invisible sobre el color de acento, enlaces sin hover ni presionado) que aparecieron en el QA del kit.
- **Regla candidata:** Antes de publicar, medir foco, hover y presionado de cada tipo de control con un navegador automatizado, tambien sobre los fondos de color de acento.
- **Herramientas:** Claude Code, Playwright, Chrome

### 2026-12-28 · caso-marca-estudio-01 · guille

- **Qué se hizo:** Web de un estudio creativo (WordPress con constructor visual): video incrustado como fondo del hero y 3 imágenes nuevas en el menú desplegable de servicios. Segunda vuelta pedida por el dueño: que el video arranque solo y que el hero sea más alto. Aprobado por el dueño.
- **Salió bien:** Cada imagen del menú se asignó por el icono que representa y se comprimió (152 KB a 8 KB). Antes de tocar el video se diagnosticaron las causas de que no arrancara (portada tapada 5 s y espera a la carga, animaciones reducidas o ahorro de datos lo bloqueaban, sin reintento si el navegador frenaba el arranque): pasó a moverse en unos 3 s. El alto siguió la proporción del video en computador y se limitó en móvil para no cortar las palabras. Respaldo con script de reversa.
- **Salió mal / incidencia:** La primera entrega se dio por buena porque el video se reproducía, pero el dueño no lo veía arrancar solo y lo quería más alto. No se confirmó en qué equipo lo vio; no se probó en teléfonos reales, Safari ni Firefox. El ejecutor no cargó esta skill. Arrancar aun con animaciones reducidas es un compromiso de accesibilidad, con botón de pausa. Incidencia: La primera purga de caché respondió que tuvo éxito y siguió sirviendo la página vieja: hubo que purgar por URL. El reproductor incrustado muestra sus botones unos segundos en cada vuelta y no se pueden quitar.
- **Regla candidata:** En un hero con video de fondo, acordar antes de entregar: si debe arrancar siempre solo (también con animaciones reducidas, con botón de pausa) y qué alto se espera; preferir archivo propio a un reproductor incrustado; medir cuánto tarda en moverse, no solo si reproduce.
- **Herramientas:** WordPress, constructor visual, caché de página, navegador integrado, WP-CLI

### 2026-12-28 · caso-ds-01 · guille

- **Qué se hizo:** QA visual, de botones y de animaciones de seis paginas de servicio con dos revisiones de modelo; correcciones en local, publicacion con respaldo aprobada por el usuario y verificacion en vivo por hash y clics reales
- **Salió bien:** separar la revision visual de la de interaccion encontro dos fallas graves distintas (contenido inalcanzable en movil y un boton de video sin accion); probar con clics y teclado reales sobre el sitio publicado
- **Salió mal / incidencia:** una prueba de visibilidad con espera corta dio un falso positivo en secciones con entrada animada; el guion de publicacion salio con saltos de linea de Windows y habia que convertirlo antes de subirlo Incidencia: con animaciones ligadas al scroll, las capturas de pagina completa deben hacerse con movimiento reducido y la prueba de visibilidad debe esperar al menos 400 ms
- **Regla candidata:** en el QA de una web, incluir una pasada propia de interaccion (hover, pulsado, foco, teclado, movimiento reducido) ademas de la visual
- **Herramientas:** no indicadas

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
| El hero queda exento del 80/80 (hoy exento en `SKILL.md`, checklist y validador, marcado "por confirmar") | `caso-home-01`, `caso-landing-industrial-01` | Pendiente de confirmación del mantenedor |
| Las imágenes de un bloque de UI que aporta el usuario son referencia visual, no entregable | `caso-landing-industrial-01` | Solo proyecto; promover si se repite |
| Marcar como "solo web" en el handoff lo que Figma no representa sin trucos | `caso-home-01` | Candidata |
| En grids de 2 columnas que colapsan a 1 en móvil, declarar grid-template-columns: minmax(0,1fr) y min-width: 0 en los hijos para evitar desborde horizontal. | caso-landing-planes-01 | candidata |
| Si un antes/despues no se entiende (mismo encuadre o dos objetos distintos), usar una sola foto 'trabajo hecho'; validar que el titular no contradiga lo que muestra la foto. | caso-redes-01 | candidata |
| Antes de actualizar un Figma que el usuario ya editÃ³, leer su estructura y preservar sus componentes y variaciones; recortar las imÃ¡genes al encuadre exacto antes de subirlas; generar los estados de una interfaz con atributos, nunca con reemplazos globales de texto. | caso-web-universidad-02 | candidata |
| En páginas con mucho contenido tabular, usar pestañas solo para contenido paralelo y dejar visible la comparativa; documentar en Figma los estados de pestañas en un frame aparte. | caso-marca-estudio-01 | candidata |
| Cuando el usuario corrige a mano en Figma, tratar Figma como fuente: diff de textos visibles Figma↔HTML y reportar explícitamente los cambios de copy y de campos de formulario. | caso-marca-estudio-01 | candidata |
| Preferencia del usuario: las imágenes no se repiten entre láminas de un mismo carrusel (confirmar con más casos antes de volverla regla). | caso-carrusel-01 | candidata |
| Sin personas con gesto negativo en piezas de marca: objeto 3D, ilustracion o gesto neutro o positivo | caso-video-blog-01 | candidata |
| Antes de publicar certificados o diplomas escaneados, revisar visualmente cada uno y tapar en la imagen cualquier número de documento de identidad; no confiar en la extracción de texto del PDF. | caso-web-sobre-mi-01 | candidata |
| Los naranjas de marca brillantes rara vez pasan AA con texto blanco en botones (~2.5:1). Para CTA con texto usar una variante mas profunda/terracota (reposo >=4.5:1) y reservar el naranja brillante a acentos sin texto; validar con contraste computado, no a ojo. | caso-landing-evento-01 | candidata |
| Cuando el cliente pide copiar los colores de otra web suya, mirar la referencia renderizada y reproducir su proporción de fondo/acento (no solo los hex); confirmar con una captura antes de publicar. | caso-landing-inversion-01 | candidata |
| Al acomodar un Figma existente al método, comprobar también el ancho de los rellenos full-bleed (imagen y overlay): deben ir a 1920 aunque el contenido respete el padding de 240. Un solo caso: sigue como candidata. | caso-web-hotel-01 | candidata |
| En rectángulos absolutos de fondo (imagen y overlay) usar constraints Stretch desde el principio. En una fila de cards con alturas de contenido desiguales, dejar la más alta en Hug y el resto en Fill; con todas en Fill la fila no se ajusta. Mismo caso que la candidata anterior de full-bleed: siguen siendo candidatas hasta un segundo caso. | caso-web-hotel-01 | candidata |
| Ninguna | caso-migracion-01 | candidata |
| En documentos comerciales: medir el desborde de cada página por código antes de exportar y evitar símbolos fuera del subconjunto latino de la fuente de marca. Candidata: falta un segundo caso. | caso-presupuesto-01 | candidata |
| En un CV, no escribir ningún dato de contacto o disponibilidad que no esté en una fuente; ante conflicto entre fuentes, usar la del sitio propio y dejarlo marcado para confirmar (1 caso). | caso-cv-01 | candidata |
| Tras importar a Canva, compensar top ≈ -0,1 x font-size en titulares Montserrat 800 (101 px: -9/-10; 127 px: -13; 156 px: -16; 116 px: -12) y -1/-2 px en textos de 56-58 px; verificar exportando y comparando bandas de texto con el render del HTML. | caso-carrusel-02 | candidata |
| Al montar titulares serif ultrabold >=90 px en Canva, subirlos ~0.07-0.08 em tras importar y medir por exportación; verificar el desfase en cada lámina (candidata: falta un segundo caso). | caso-carrusel-02 | candidata |
| Antes de montar texto sobre foto, comprobar que hay zona pareja con contraste suficiente; no resolverlo con sombras. Si la foto no la tiene, pedir o generar fondo, o usar un bloque liso tras preguntar. | caso-marca-unas-01 | candidata |
| En Figma, despues de redimensionar un marco con imagenes, verificar por script que ninguna quede distorsionada. | caso-ds-03 | candidata |
| Cuando el dueño pide usar el menu de un sitio existente, confirmar si conserva el tema claro u oscuro del sitio o sigue la guia. | caso-ds-03 | candidata |
| Antes de publicar, medir foco, hover y presionado de cada tipo de control con un navegador automatizado, tambien sobre los fondos de color de acento. | caso-ds-01 | candidata |
| En un hero con video de fondo, acordar antes de entregar: si debe arrancar siempre solo (también con animaciones reducidas, con botón de pausa) y qué alto se espera; preferir archivo propio a un reproductor incrustado; medir cuánto tarda en moverse, no solo si reproduce. | caso-marca-estudio-01 | candidata |
| en el QA de una web, incluir una pasada propia de interaccion (hover, pulsado, foco, teclado, movimiento reducido) ademas de la visual | caso-ds-01 | candidata |

### Decisiones pendientes heredadas (del cierre del 2026-10-09)

1. ¿El **hero** queda exento del 80/80? (afecta `SKILL.md`, checklist y validador).
2. ¿Aplicar la jerarquía principal/secundarias también en Codex (`AGENTS.md`) y Gemini (`GEMINI.md`)? Texto listo en el anexo.
3. Riesgo de secundarias con descripción amplia que pueden activarse solas y competir (`anthropic-skills:taste-unified`, `impeccable`, `ui-ux-pro-max`, `ckm:design`, `design-taste-frontend`, `high-end-visual-design`). Cambio mínimo propuesto si ocurre: anteponer a su `description` "Secondary skill — invoke only via direct-visual-design or when the user names it." (las que vienen de un plugin de cuenta quizá no sean editables).
4. Otros pendientes menores: verificar `proyectos/caso-landing-industrial-01.md` contra su Figma; decidir qué fill duplicado es canónico; `scripts/export_portable.py` no exporta `conocimiento/`, `memoria/` ni `proyectos/`; ¿unificar preferencias generales en una sola fuente?

## 6. Anexos heredados

### Jerarquía principal / secundarias — nombres verificados en disco (Claude Code, 2026-10-09)

| Grupo | Skills |
|---|---|
| (i) Criterio/estilo | `<usuario>-frontend-design` (propia del mantenedor), `frontend-design`, `anthropic-skills:taste-unified`, `design-taste-frontend`, `high-end-visual-design`, `gpt-taste`, `minimalist-ui`, `industrial-brutalist-ui`, `stitch-design-taste`, `emil-design-eng`, `impeccable`, `ui-ux-pro-max`, `redesign-existing-projects`, `ckm:brand`, `ckm:design-system`, `ckm:ui-styling` |
| (ii) Ejecución con herramienta | `figma:figma-use` (**obligatoria antes de `use_figma`**), `figma:figma-design-to-code` (**obligatoria antes de `get_design_context`**), `figma:figma-generate-design`, `figma:figma-generate-library`, `figma:figma-create-new-file`, `figma:figma-code-connect`, `figma:figma-use-figjam`, `figma:figma-use-slides`, `figma:figma-use-motion`, `figma:figma-implement-motion`, `figma:figma-generate-diagram`, `figma:figma-generative-plugins`, `figma:figma-shaders`, `figma:figma-swiftui`, `figma`, `figma-master`, `freepik-imagegen`, `imagegen-frontend-web`, `imagegen-frontend-mobile`, `image-to-code`, `brandkit`, `ckm:design`, `ckm:banner-design`, `ckm:slides`, `adobe-suite`, `anthropic-skills:open-design` |
| (iii) Plataforma | `odoo-website-design-to-theme`, `odoo-frontend`, `skill-web-astro` |

En Codex las `ckm` se llaman `ckm-*`; `taste-unified`/`open-design` en Claude Code vienen del plugin de cuenta `anthropic-skills`.

### Texto listo (no aplicado) para otros clientes

**`~/.codex/AGENTS.md`**, sección "## Direct visual design": sustituir la línea de memoria por

```markdown
- Record approved general learnings in `<repo>/skills/direct-visual-design/memoria/preferencias-generales-aprobadas.md`; brand memories are indexed in `<repo>/skills/direct-visual-design/proyectos/INDICE.md` (case codes only).
- `direct-visual-design` is the primary, orchestrating design skill. Other design skills are secondary: do not invoke them directly; load `direct-visual-design` first and use its routing table ("Skill principal y skills secundarias" in its SKILL.md), unless the user names a skill explicitly. In Codex the ckm skills are named `ckm-*`.
- For websites/landings designed in HTML for Figma, follow the skill's "Método de entrega HTML→Figma (Guille)".
```

**`~/.gemini/GEMINI.md`** (Antigravity y VS Code) — añadir al final, solo si la skill está instalada allí (no verificado):

```markdown
## Direct visual design
- `direct-visual-design` is the primary design skill (source: `<repo>/skills/direct-visual-design/`). Other design skills are secondary and are used through its routing table unless the user names one explicitly.
- For websites/landings designed in HTML for Figma, follow its "Método de entrega HTML→Figma (Guille)".
```

### Dónde está lo demás

- Método: `references/html-to-figma-method.md` · patrones: `references/web-patterns-from-examples.md`.
- Base de conocimiento: `conocimiento/`, `ejemplos/`, `memoria/`, `proyectos/INDICE.md`.
- Si el usuario usa Obsidian (`obsidian_vault`), sus notas de proyecto y el registro de skills (`obsidian_registry_note`) son una capa extra; no son necesarias para usar la skill.
