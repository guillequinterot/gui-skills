# Gramática de cortes, encuadre y acentos

**Origen:** 8 videos de YouTube sobre edición, en español (V1–V8, identificadores en `fuentes-analizadas.md`). Análisis revisado con
fotogramas, transcripción y medidas; cada técnica se montó en una pieza corta «sin» y «con» en FilmCraft. Solo ideas y medidas: no se
copió material. **Nadie ha oído las pruebas** y las cifras son valores de partida.

**Regla** = vista en 3 o más videos y comprobada. **Candidata** = vista en 1 o 2. Las reglas duras de `edit-craft.md` mandan siempre.

## 1. Reglas: qué corte usar
| Técnica | Cuándo y cómo | Partida | Visto en |
|---|---|---|---|
| **Corte J** | Llevar al plano siguiente: su sonido entra antes que su imagen | 0,5–1 s | V1 5:57 · V2 3:07 · V3 6:19 · V7 1:19 |
| **Corte L** | Sostener una idea o ver una reacción: el sonido del plano anterior sigue sobre la imagen nueva | 0,5–1 s | V1 6:42 · V2 3:07 · V3 6:19 · V7 1:37 |
| **Cortar en la acción** | Unir dos tomas a mitad del mismo gesto, nunca con la persona quieta. En un golpe, el plano cerrado entra antes del contacto | ~0,3 s antes del golpe | V1 7:26 · V2 2:13 · V7 0:27 y 1:01 (V3 6:39, solo dicho) |
| **Match cut** | Unir por forma o por movimiento: mismo centro, tamaño y dirección. Corte seco o fundido corto | fundido de 0,33 s | V1 1:24 · V3 6:34 · V7 3:09 y 3:19 (V2, como gesto repetido) |
| **Transición resuelta al grabar** | Mano, barrido o lente tapado al final de A y al principio de B; se corta en el punto más tapado o más rápido, en el mismo sentido | 0,6–0,9 s en total | V1 4:09 · V2 1:13 · V5 8:02 |

La transición al grabar se decide **antes** de rodar: apunta en la lista de tomas la salida de una y la entrada de la otra.

## 2. Reglas: encuadre y pantalla
| Técnica | Cuándo y cómo | Visto en |
|---|---|---|
| **Abierto y cerrado a cámara** | Salto con corte seco entre dos encuadres al cambiar de frase o de idea. Graba con resolución de sobra; la cara no debe cambiar de sitio (la prueba usó ×1,5) | V3 7:10 · V5 7:31 · V6 7:30 · V7 0:05 · V8 0:06 |
| **Dibujar encima** | Flecha, círculo o guía que señala lo que se dice en ese momento | V1 5:57 · V4 1:32 · V6 3:52 · V7 2:18 · V8 5:26 |
| **Tarjeta de sección** | Título corto antes de cada tema; con número si es una lista | Los 8; numerada en 6 |
| **Antes y después** | Misma toma, mismo encuadre y rótulo; corte seco o cortinilla de ~0,4 s | V2 2:25 · V3 2:15 · V4 4:45 · V5 9:26 · V6 5:45 · V8 11:30 |
| **Enseñar la línea de tiempo** | Si se explica edición, dibujar los clips y su solape | V1 5:57 · V2 3:30 · V3 6:19 · V5 1:34 · V6 3:52 · V7 1:19 |
| **Destello o quemado** | Recurso **puntual** para entrar o salir de sección. Dos formas: corte bajo el pico (V5, V6), o se quema la tarjeta y luego corte seco (V7) | V5 7:52 · V6 1:09 · V7 2:39 |

## 3. Reglas: sonido y medida
| Técnica | Cuándo y cómo | Visto en |
|---|---|---|
| **Sonido por tipos y capas** | Cada efecto con un trabajo (paso, golpe, pausa, ambiente). Las capas se suman en frecuencias distintas. **Deja sitio antes de la voz:** en la prueba, la voz encima borró la diferencia | V3 1:27 · V4 11:36 · V5 5:47 · V6 6:50 |
| **Música según la emoción** | Elegirla por lo que debe sentir cada tramo, no por moda | V3 2:50 · V5 7:38 · V6 5:33 |
| **Parar la música** | Silencio real antes de lo importante. V4 calla 3,5 s antes de enseñar el color | V4 4:31 · V5 5:00 · V6 5:57 |
| **Contención** | Un acento donde importa; si el efecto se nota más que el mensaje, sobra | V3 2:42 · V5 2:05 y 9:32 · V7 3:28 |

Coincide con `sound-design.md` §2: un corte duro no lleva whoosh por costumbre.

## 4. Candidatas (1 o 2 videos)
- Dejar aire al hablar y cortar entre frases (V3 6:56, V5 0:24). V4 2:47 pide recortar los silencios pequeños: depende del ritmo de la pieza. No cortar dentro de una palabra ya es regla dura.
- Unión de voz con fundido de **potencia constante** (V5 1:57; en ffmpeg, `acrossfade` con `c1=qsin:c2=qsin`). Hoy se usa `tri`: comparar escuchando antes de cambiar.
- Cortes al pulso (V6, V7) · curva de ritmo que acelera (V5, V6) · palabra grande con la voz (V5, V6) · blanco y negro como ruptura (V5, V6) · textura de acabado (V3, V4) · color con referencia (V4, V8) · guiar la mirada entre planos (V7, V8).

## 5. Comprobar antes de entregar
1. J y L: el desfase entre sonido e imagen, contado en cuadros.
2. Corte en la acción y match: los dos cuadros de la unión, uno al lado del otro.
3. Comparaciones «sin» y «con»: que cambie **una sola cosa**. Dos de las 16 pruebas fallaron por esto o por taparse con la voz.
4. Sonido: medir y dar los minutos exactos para que una persona escuche.
