# Medición

Se mide para decidir qué repetir, cambiar o soltar. Pocas cifras, siempre con red, periodo y fuente.

## 1. Qué mirar según el trabajo

| Trabajo | Principal | Apoyo |
|---|---|---|
| **Atraer** | vistas de no seguidores | tasa de salto, tiempo de visualización, envíos |
| **Conectar** | comentarios con contenido y respuestas | guardados, personas que repiten en el mes |
| **Vender** | conversaciones con intención, citas, ventas | llegadas a la web, motivos de «no» |
| **Llevar a un artículo** | llegadas al artículo desde redes | lectura y acción en la página ([07](07-articulo-y-redes.md)) |

- **Tasa de salto (Reels):** porcentaje de vistas que se saltan en los primeros 3 segundos. Habla del arranque; el tiempo de visualización, de si la promesa se cumplió.
- **Comunidad [P]:** contar al mes las personas que comentaron o respondieron en dos semanas distintas, y las conversaciones entre miembros. Se cuenta sin guardar nombres en el repo.
- **Seguidores:** dato secundario.

## 2. Comparar bien

- Contra la **mediana propia** de las últimas 10 a 20 piezas del mismo formato y red. Con menos piezas, escribir «sin línea base».
- A la misma edad: siete días contra siete días.
- Orgánico y pagado por separado.
- Una pieza que despega no es una regla; tres sobre la mediana son un candidato **[P]**.
- Que las ventas suban después de publicar no prueba que la pieza las causó. Preguntar a cada cliente cómo llegó.

## 3. Search Console para las redes

Desde el 29 de julio de 2026 cualquiera puede añadir sus cuentas de Instagram, TikTok, X y YouTube como **propiedades de plataforma** en Search Console, y ver consultas, clics e impresiones de esos posts en Google.

- El dueño añade y verifica **cada cuenta**; los datos tardan unos días y empiezan al configurarla. Conviene hacerlo antes de necesitarlos.
- Solo mide Google (búsqueda, Discover y Noticias), no las vistas dentro de la app.
- Uso: consulta que ya trae gente → gancho o segunda parte; si se repite → `seo-content-system`.

## 4. Informe mensual (una página)

1. Meta y cómo va, con la línea base.
2. Qué se publicó: atraer / conectar / vender, y cuántas piezas se descartaron en la puerta.
3. Tres preguntas que funcionaron y con qué gancho.
4. Conversaciones, citas, ventas y llegadas a la web; «sin dato» donde no haya.
5. Preguntas nuevas que pasan a SEO.
6. Qué se repite, qué se cambia y qué se deja.
7. Qué no se pudo medir.

## 5. Registro de ganchos (`templates/registro-ganchos.csv`)

Una fila por versión publicada (`estado` `publicado` o vacío). Las opciones guardadas sin publicar van con `estado` `finalista` o `descartado`, sin cifras y con el motivo en `conclusion`; no entran en ninguna mediana ni comparación **[P]**. `que_cambio` lleva **una** sola variable frente a `version_de`; si cambiaron dos, la comparación no vale. `edad_dias` dice cuándo se leyó la cifra. Las conclusiones se escriben como hipótesis hasta repetirse.
