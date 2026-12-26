# Estilo de motion aprobado: el punto de partida de todo video nuevo

> **Preferencia del usuario (mantenedor), 2026-12-26.** Sobre el reel completo: «UUFFF ahora siii jajaja». Y la
> orden: «Ve anotando en la skill de videos que asi quiero los videos».
> Vale **por defecto** para sus próximos videos, también los de proyectos que se trabajan aparte. El encargo o el
> pedido del momento mandan sobre este archivo. Origen: `python scripts/save_approved.py suggest --tag estilo-preferido`.

**Colores, tipografía, logo y tono salen de la marca de cada proyecto**, no del reel de origen. Se hereda el
**método**. Si la marca prohíbe un recurso (degradados, vidrio), dilo y pregunta antes de producir.

Si choca con `motion-doctrine.md` §1 o `motion-recetas-y-camara.md` §9 (quietud, sin deriva ni movimiento ambiente),
en las piezas de este usuario manda este estilo: la pieza aprobada tiene cámara y fondo en movimiento continuo.
También choca con `motion-recetas-y-camara.md` §10 («nunca sobreimpulso en texto»): el titular aprobado entra con sobrepaso
**moderado**. Cómo mover cada elemento (curva, desfase, arco, anticipación): `principios-animacion.md`, aprobado el mismo día.

## 1. Qué rechazó

La versión anterior (10 escenas en 37,7 s) la llamó «genéricas» y pidió animaciones «mas pro». Las causas las
diagnosticó el orquestador sobre las hojas de contacto, y la versión que las corrigió fue la aprobada:

- la misma plantilla en todas las escenas: dibujo arriba, frase al centro;
- fondos planos, dibujos de línea y barras grises en lugar de interfaz;
- sin profundidad ni cámara: cada cosa aparece y se queda quieta (11 tramos quietos de 1 s o más);
- primeros 2–3 s casi sin cambio, objetos pequeños y cerca de la mitad inferior vacía.

## 2. El método

| Qué | Cómo se hizo en la pieza aprobada |
|---|---|
| **Un objeto protagonista** que continúa | Una ventana 3D con vidrio que no sale de cuadro. Todo pasa dentro de ella o nace de ella: una palabra de la frase se vuelve el botón, otra se vuelve las figuras. Las escenas se **transforman**, no se cortan |
| **Profundidad** | Capas: fondo de 2–3 luces (degradados radiales) que derivan, formas de vidrio con paralaje según su profundidad, ventana con canto trasero y sombra, barrido de brillo, grano fino (PNG, opacidad ~0,55) |
| **Cámara** | Siempre viva y suave: empuje 1,00–1,075, desplazamiento de ±25 px, giro de la ventana en Y entre −21° y +10° (`perspective` 2100 px), pasando por las poses sin frenar en cada una (Hermite monótona) |
| **Titulares** | Peso 300 y **una** palabra clave en color de marca con peso 700; sin subrayados ni cajas. Grandes (72–178 px en 1080 de ancho), arriba, alineados a la izquierda. El color de acento claro va como texto solo sobre fondo oscuro |
| **Texto en movimiento** | Palabra por palabra con máscara: entra subiendo en ~0,5 s, escalonado 0,07 s, con sobrepaso moderado y giro leve; sale hacia arriba en ~0,26 s |
| **Ritmo** | Se mueve desde el **fotograma 1** (el primero ya se entiende solo) y **sin tramos quietos** (criterio: ninguno > 0,8 s), tampoco al final de cada escena ni del video |
| **Desenfoque de movimiento** | Solo en los elementos rápidos (filtro SVG direccional, proporcional a la velocidad). **No** promediar subfotogramas (240 fps + `tmix`): deja copias fantasma del texto |
| **Cambios de ambiente** | El fondo pasa de oscuro a claro o a color de acento entre ideas, sin golpe |
| **Interfaz creíble** | Ventana, campos, botón, chat y tarjetas genéricos con texto legible; sin logos de terceros ni datos inventados |
| **Zonas seguras** (9:16) | Lo esencial fuera de la columna derecha de botones y de la franja inferior: borde derecho del objeto hacia x ≤ 960, texto más bajo hacia y ≈ 1450 |
| **Sonido** | Efectos CC0 (`assets/sfx-cc0/`) en cada golpe de la animación (77 en 37,7 s), bajos y con variación de tono en las repeticiones; los barridos se alinean por el pico y el resto por el inicio |
| **Voz clara** | Voz + efectos a ≈ −14 LUFS; música ≈ 13 dB por debajo y 4 dB más donde la pista sube. Final −14,3 LUFS, pico −1,4 dBFS |
| **Entregables** | MP4 1080×1920 a 30 fps, portada que se entiende sola (recorte 3:4) y SRT |

## 3. Flujo que funcionó

1. Readback y **3 cuadros de estilo** (PNG) revisados a la vista.
2. **Muestra de ~12 s** (las tres primeras escenas, con sonido) y **aprobación del usuario antes del video completo**.
3. Video completo con el mismo guion, voz y música, sin cambiar lo aprobado; el empalme con la muestra, invisible.
4. Copia de la fuente de la muestra antes de tocarla; nada aprobado se sobrescribe.

Costo medido (PC del mantenedor): muestra ~40 min; resto ~75 min; cada render completo ~9 min.

## 4. Controles de QA (sobre el MP4 final)

| Control | Resultado en la pieza aprobada |
|---|---|
| `motion_energy.py` | 0 fotogramas casi inmóviles de 1130; ningún tramo quieto ≥ 0,5 s |
| Saltos aislados entre fotogramas | ninguno |
| `verify_entrega.py` | pasa: 37,700 s, BT.709, −14,3 LUFS, pico −1,4 dBFS |
| Voz sobre música y efectos (ventanas de 100 ms) | mediana 13,6 dB; percentil 10: 3,8 dB |
| Transcripción del audio final contra el guion | 99 de 100 palabras iguales (la otra, un número escrito en cifra) |
| `hyperframes check` | 0 errores; contraste 49/49 en AA |
| Vista: hoja de contacto cada 0,5 s y 4–10 fps en transiciones y últimos 8 s | sin texto cortado en reposo ni solapes que se queden |

## 5. Fallos que se corrigieron (revísalos antes de entregar)

- El titular oscuro del final aparecía encima de los primeros 11,5 s: se vio en la hoja de contacto.
- El texto de un botón salía diminuto; una pregunta se salía de su tarjeta.
- El borde del objeto y las marcas del chat caían bajo los botones de la red: objeto al 95 % y 20 px a la izquierda.
- La música subía a los ~21 s y tapaba la voz: −4 dB en ese tramo.
- Desenfoque por acumulación de fotogramas: copias fantasma, descartado.
- Un render se cortó por el límite de tiempo de la herramienta: lanzarlo en segundo plano.

## 6. Lo que la aprobación no confirmó

Aprobó la pieza completa. No se pronunció por separado sobre el gusto de efectos y música ni sobre la bajada de
volumen, y las zonas seguras y la compresión de la red **no se probaron en un teléfono**.
