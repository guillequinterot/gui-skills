# Qué contenido hacer: escucha, búsqueda y cruce

La búsqueda y las redes comparten **la pregunta de la persona**, no la cifra. La búsqueda dice qué se pregunta y para qué; las redes muestran con qué palabras y si importa tanto como para responder o enviarlo.

## 1. Reunir frases (en este orden)

1. **Lo propio:** comentarios, mensajes, llamadas, correos, preguntas antes de comprar, motivos de «no». Sin nombres ni usuarios.
2. **Search Console de las redes propias:** consultas de Google que ya llevan a los posts (sección 4).
3. **Buscador de cada red, a mano:** escribir el tema y anotar sugerencias y palabras que se repiten en los resultados (en TikTok, ver las reglas de la sección 4).
4. **Opcional, si está disponible: exploración de `seo-content-system`** (`references/keyword-research-exploration.md` de esa skill): temas que la persona busca y la marca no conoce. Sin ella se sigue con las demás fuentes.
5. **Comentarios públicos** en cuentas del sector: qué se pregunta y nadie contesta.

Anotar cada frase tal como se dijo, con red, fecha y **veces que apareció**. Contar **antes** de limpiar: al quitar duplicados se pierde la repetición, que es la señal.

## 2. Clasificar la frase (no necesita la skill SEO)

| Campo | Valores | Se decide por |
|---|---|---|
| `quien_busca` | cliente · curioso · colega · por validar | quién lo dijo y para qué |
| `intencion` | saber · comparar · contratar o comprar · por validar | lo que quiere hacer con la respuesta |
| `etapa` | descubrimiento · consideración · decisión · por validar | qué tan cerca está de elegir |
| `evidencia_busqueda`, `senal_social` | dato con fuente y fecha · sin dato | lo que se vio, no lo que se supone |

Si la frase no alcanza para decidir, `por validar`. Con eso la ficha está completa.

### Enriquecimiento opcional con `seo-content-system`

Solo si está disponible y aporta:

| Para decidir | Usar | No usar |
|---|---|---|
| Tema | ángulos de exploración; quién lo busca (cliente, curioso, colega) | orden por volumen de Google |
| Trabajo de la pieza | intención y etapa como punto de partida | «informativa = atraer» como regla fija |
| Formato | tipo de resultado que domina, como pista | copiar el formato del buscador |
| Gancho | la frase literal y su modificador («cuánto cuesta», «A o B») | la keyword suelta, sin situación |

Punto de partida **[P]**: duda general → atraer; comparación o criterios → conectar; precio, contratar o alcance → vender. Un tema que en Google se descarta por competencia puede ser bueno en redes, y uno muy buscado puede no interesar aquí.

### Scripts `kwr_*` de `seo-content-system` (opcionales)

Leídos el 2026-12-26: **ninguno consulta redes sociales**.

| Script | Uso en redes |
|---|---|
| `kwr_expandir.py` | arma frases **para teclear a mano** en el buscador de cada red; son hipótesis |
| `kwr_limpiar.py` | limpia el banco (columna `keyword`); deja los descartes con motivo |
| `kwr_fuentes_gratis.py` | qué está en auge hoy en el país y visitas a Wikipedia: contexto, no demanda |
| `gsc_solo_lectura.mjs` | consultas de la web propia → ganchos. Con una propiedad de red social: **sin probar** |
| `kwr_serp_agrupar.py`, `kwr_veredicto.py` | no: juzgan páginas en Google |

## 3. Cruzar **[P]**

| | Señal social: la pregunta se repite o la pieza genera respuestas | Sin señal social |
|---|---|---|
| **Evidencia de búsqueda** | artículo o página de origen **y** serie en redes | página; una sola pieza social de prueba |
| **Sin evidencia de búsqueda** | solo redes; si la pregunta sigue repitiéndose, volver a mirar | descartar por ahora |

Qué cuenta como señal se fija por proyecto (por ejemplo, tres personas distintas en un mes). Los «me gusta» solos no bastan. Que un tema tenga señal social **no** justifica crear una página: eso lo decide `seo-content-system`.

### Arranque: cuenta nueva o sin línea base **[P]**

Sin línea base ([06](06-medicion.md), sección 2: menos de 10 piezas del mismo formato y red) es normal que ningún tema tenga señal social. Mientras dure:

- Una pieza de prueba por ficha, sin series. El ritmo se llena con **fichas distintas**; si no alcanzan, se publica menos.
- Una frase `oída` sin evidencia de búsqueda también puede tener su pieza de prueba.
- Uno o dos formatos fijos, para poder comparar.
- Las piezas de conectar cierran con una pregunta que alguien pueda contestar, y a quien escribe se le pregunta cómo llegó.

La ficha que consiga señal pasa al cruce normal sin esperar.

## 4. Fuentes gratis de búsqueda social

Estado y enlaces en [08-fuentes.md](08-fuentes.md). Ninguna da el volumen exacto de búsquedas dentro de una red.

| Fuente | Qué da | Cuidado |
|---|---|---|
| **Search Console, propiedades de plataforma** (Instagram, TikTok, X, YouTube) | consultas, clics e impresiones de tus posts **en Google** | no mide lo que pasa dentro de la app; el dueño verifica cada cuenta |
| **YouTube Studio, tendencias** | búsquedas de tu audiencia en 28 días y huecos de contenido | parte de los datos solo existe en algunos países e idiomas |
| **TikTok Creator Search Insights** | temas muy buscados y temas con pocos videos | disponible en «regiones selectas»: comprobar en la cuenta |
| **Google Trends → YouTube Search** | interés relativo de 0 a 100 | no es volumen; lo poco buscado sale como 0 |
| **Pinterest Trends** | búsquedas y guardados en el tiempo | cuenta de empresa; no todas las regiones |
| **Buscador de la red, a mano** | sugerencias y lenguaje | resultados personalizados: es pista, con fecha |

Reglas: mirar a mano o por la herramienta oficial; **no automatizar** la recolección (TikTok, YouTube e Instagram no lo permiten sin permiso). No escribir nombres de clientes en herramientas de terceros.

**TikTok, consulta a mano** (versión para cuentas fuera de EE. UU., EEE, Reino Unido, Suiza e India; condiciones abiertas el 2026-12-26, enlaces en [08](08-fuentes.md)):

- **Hasta el 13-ene-2027:** la versión vigente prohíbe los scripts automáticos; no menciona buscar, leer y anotar a mano.
- **Desde el 14-ene-2027:** prohíbe además extraer datos o contenido a mano sin aprobación escrita, sin definir «extraer». Desde esa fecha no se copian listas, comentarios ni conteos de la plataforma sin releer las condiciones y que el dueño decida. Alternativa: Creator Search Insights y los comentarios que el dueño recibe en sus propias piezas, según lo que permitan esas condiciones.
- En otra región, leer la versión que aplique a la cuenta.

## 5. Que la red entienda de qué va

- **Instagram:** la búsqueda se compara con nombre de usuario, nombre, biografía, pie de foto, hashtags y lugares; las palabras van en el pie, no en los comentarios.
- **YouTube:** título, etiquetas, descripción y contenido del video, más interacción y calidad.
- Que el texto en pantalla o la voz ayuden a salir en las búsquedas de Instagram o TikTok es **[V]**: no encontramos fuente oficial. Se escriben para la persona.
- YouTube largo, Reddit y Quora: siguen en `seo-content-system` (`references/channel-diversification-and-youtube-seo.md` y `references/community-search-reddit-quora.md`).

## 6. Ficha del tema (`templates/ficha-tema.csv`)

Una fila por tema. Ejemplo **inventado**, estudio de cocinas a medida:

| Campo | Valor |
|---|---|
| frase_buscada / frase_hablada | «cocina integral precio» / «me dieron dos precios y no entiendo la diferencia» |
| intencion / etapa / quien_busca | comparar / consideración / cliente |
| evidencia_busqueda / senal_social | consulta en Search Console, 90 días / 4 mensajes en un mes |
| cruce / trabajo | página y serie / conectar |
| creencia | «todas las cocinas son iguales por dentro» |
| prueba_propia | dos cotizaciones propias con los datos tapados |
| origen / derivados | artículo sobre qué cambia el precio / reel de la bisagra, carrusel de tres renglones |
| accion / destino | leer la guía / URL del artículo |
| medida | llegadas al artículo y mensajes con cotización |
| red_o_fuente / veces | `oída`: mensajes directos, último mes / 4 |
| estado | lista |
| fuente_y_permiso | cotizaciones en la carpeta del proyecto; son propias y van sin datos de clientes |
| falta | nada |

Sin `prueba_propia` la ficha no pasa a texto: es lo primero que preguntará la puerta.

### Qué basta para redactar **[P]**

La etiqueta de la frase va al principio de `red_o_fuente`:

| Etiqueta | De dónde sale la frase | ¿Se puede redactar? |
|---|---|---|
| `oída` | la dijo o escribió una persona: comentario, mensaje, llamada, correo o comentario público del sector | sí; «me preguntan» solo si se lo preguntaron a la marca |
| `buscada` | Search Console o sugerencia de autocompletar, con fuente y fecha | sí, como pieza de prueba; nunca se presenta como dicha por un cliente. Autocompletar no dice cuántos la buscan |
| `supuesta` | la escribió el equipo o la IA, o se dedujo de artículos o resultados web | no: queda `por validar` |

### Estado y columnas de la ficha **[P]**

| `estado` | Significa |
|---|---|
| `por validar` | falta una frase `oída` o `buscada`, la prueba propia o un permiso; no pasa a texto |
| `lista` | tiene todo eso: puede pasar a texto |
| `en uso` | ya tiene pieza en el calendario; su avance se mira allí |
| `descartada` | no se hará; el motivo va en `falta` |

- `fuente_y_permiso`: dónde está la prueba (archivo o enlace y fecha) y, si aparece alguien, su permiso escrito.
- `falta`: lo que se necesita para avanzar y quién lo tiene.
