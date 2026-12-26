# Los 12 principios de animación: reglas y valores de partida

> **Principios aprobados por el usuario (mantenedor), 2026-12-26**, tras ver las 12 pruebas juntas: «los 12 fundamentos
> quedaron geniales». Lo aprobado son los **principios**. Las **cifras** vienen de un solo autor (12 videos de un canal de
> animación de personajes, V1–V12 en `fuentes-analizadas.md`) y son **punto de partida**, no norma. **(I)** = inferido, el video no lo muestra.

Cuadros a **24 fps**; a 30 fps, multiplica por 1,25. Las cifras se revisaron fotograma a fotograma y los 12 principios se
reprodujeron en EffectCraft 0.27.0 (§3). Con HyperFrames **no** se han reproducido estas recetas.

## 1. Qué usar según la pieza

| Pieza | Principios | Cuidado |
|---|---|---|
| **Marca, producto, interfaz, redes** | acelerar y frenar, timing, arcos, desfase, anticipación pequeña, acción secundaria, pose clara | Estirar, aplastar y rebotar solo si el objeto es blando o la pieza es lúdica. Manda `estilo-motion-preferido.md` |
| **Personaje o mascota** | los 12 | La deformación dice el material: más deformación = más blando |
| **Explicación narrada** | acelerar y frenar, timing, pose clara | Manda la quietud de `motion-doctrine.md` §9 |

## 2. Las reglas

| # | Regla | Valores de partida (video y minuto) |
|---|---|---|
| 1 | **Estirar y aplastar.** Rápido = alargado; impacto = aplastado; el volumen se mantiene. El cambio en el choque ocurre en **1 cuadro** | Escala con X + Y = 200: 70/130 al caer, 130/70 al chocar; hasta 60/140 en algo muy blando (V2 1:41; V12 20:05). Es una aproximación: a 60/140 el área baja a 0,84. Origen en la base |
| 2 | **Anticipación.** Antes de ir, un gesto en sentido contrario; la mirada va primero | Amplia: ≈20 % del recorrido, 10 cuadros para un viaje de 20 (V3 1:20). Discreta: 10 cuadros para uno de 48, ≈4 % de recorrido (V12 14:10; amplitud calculada) |
| 3 | **Pasarse y asentar.** Llega, se pasa un poco y vuelve | Amplio: ≈21 % y vuelve en 10 (V3 1:20). Discreto: ≈4 % y vuelve en 9 (V12 15:05) |
| 4 | **Acelerar y frenar.** La curva dice el peso; lineal solo para máquinas y choques | Suave `0.33,0,0.67,1`; pesado `0.80,0,0.24,1` (V4 0:43, 1:50) |
| 5 | **Inercia y desfase.** Cada eslabón llega un poco después que el anterior | Apéndice: giro +3, curvatura +5 (V5 1:36). Brazo al caminar: brazo 0, antebrazo +1, curvatura +2 (V5 2:12). Capas iguales: +2 por capa (V12 16:02) |
| 6 | **Arcos.** Lo vivo va en curva y se orienta con ella; lo recto es mecánico | Dibujar la guía, animar una cápsula y luego añadir detalle (V6 1:10–1:39). Una voltereta sigue girando en el mismo sentido hasta caer de pie |
| 7 | **Acción secundaria.** Refuerza la principal y nunca compite | Bucle de 24; el objeto que salta, arriba cuando el cuerpo está abajo; la mirada cambia en 2 cuadros y se queda (V7 1:28) |
| 8 | **Timing.** El mismo gesto en otro tiempo dice otra cosa | Recorrido igual: 24 cuadros = ligero, 84 = pesado (V8 0:19). Aplauso cada 35 = desgana; 13 = aprobación; 6,5 = alegría (V8 1:05–1:33) |
| 9 | **Exageración.** Llevar la pose más allá, con quietud antes para que se lea | Aviso 4 cuadros → quieto 12 → golpe en 3–4 → asienta en 6; ancho ×1,8 (V9 0:03) |
| 10 | **Pose a pose y directa.** Primero las poses clave, luego intermedios; lo que cambia de forma sin parar, dibujo a dibujo | «A dos» (un dibujo cada 2 cuadros). Carrera: bucle de 20, apoyo en 0 y 10, vuelo con los dos pies en el aire en 4 y 14 (V10 1:00) |
| 11 | **Atractivo.** Una forma dominante y un color por personaje; se reconoce en silueta negra | V11 0:33, 1:04. Es criterio, no se mide |
| 12 | **Fundamentos.** Trabajar por pases, cada uno sobre el anterior: boceto → movimiento básico → principios → personalidad | V12 22:55. Bote que se apaga: 20, 16 y 12 cuadros, cada uno a ×0,75 de altura; después la regla ya no se cumple (V12 10:27) |

**Errores que ya ocurrieron al reproducirlos:** repetir el giro 0→180 en el segundo salto (el personaje cae de cabeza y
salta a derecho); confundir carrera con caminata (en la carrera hay un momento con los dos pies en el aire); y tomar
«≈1/5» como regla de anticipación (en un video es distancia y en otro es tiempo).

## 3. Cómo se hace en cada motor

`cubic-bezier(x1,0,x2,1)` equivale a influencia de salida x1·100 y de llegada (1−x2)·100, velocidad 0. Medido en EffectCraft.

| Técnica | EffectCraft 0.27.0 (**probado**, sin ventana) | HyperFrames (**sin probar** con estas recetas) |
|---|---|---|
| Curvas | `keys.easyEase`, `keys.setEase {side, speed, influence}` | `CustomEase` |
| Deformar por escala | `transform/scale`, origen en la base | `scaleX` / `scaleY`, `transformOrigin` abajo |
| Deformar por trazado | claves sobre el trazado, con los mismos vértices en cada pose | morph de `path` |
| Trayectoria curva | `keys.setSpatialTangents`; cuarto de elipse = 0,5523 × radio | `MotionPathPlugin` con `autoRotate` |
| Desfase | mismas claves corridas N cuadros | `stagger` o posición en la línea de tiempo |
| A dos | `keys.interpolation {interpolation:"hold"}` | `steps()` |
| Curvar una capa | CC Bend It, Abombar | sin equivalente directo; morph |
| Estela | Eco | copias retrasadas |

**Trampas de EffectCraft:** en capas de formas usa `capa.transform.position` (`property("Position")` devuelve la del grupo);
al emparentar, devuelve la escala del hijo a 100 %; con 3 o más claves la trayectoria nace curva (tangentes a 0 para una recta);
Eco en «Mínimo» borra la capa (usa «Componer por detrás»); `keys.transform {timeScale}` redondea a cuadro y fusiona claves;
en Ondulación el centro va fuera de la forma; `render` deja una carpeta `.effectcraft-cleanup-*` junto a la salida.

## 4. Conflictos anotados (no resueltos aquí)

| Tema | Lo que ya decía la skill | Lo que enseñan estos videos | Por ahora |
|---|---|---|---|
| Rebote | `motion-doctrine.md` §9.1: `back`, `bounce` y `elastic` no son estilo base; el rebote es el primer motivo de rechazo | Rebotar, pasarse y aplastar, como norma | **Propuesta, sin confirmar por el usuario:** separar por género. En personaje o pieza lúdica, sí; en marca, sobrepaso moderado como en `estilo-motion-preferido.md`; en explicación narrada, no |
| Sobrepaso en texto | `motion-recetas-y-camara.md` §10: nunca en texto | No lo tratan | En las piezas de este usuario vale el sobrepaso **moderado** del reel aprobado |
| Quietud | `estilo-motion-preferido.md`: ningún tramo quieto > 0,8 s | Quieto ≈12 cuadros (0,5 s) antes del golpe | Compatibles: la pausa cabe, y la cámara o el fondo pueden seguir vivos |

## 5. Lo que no se comprobó

Sonido y ritmo en tiempo real; dibujo a mano cuadro a cuadro; el editor de gráficos de la ventana de EffectCraft; una pieza de
marca real hecha con estos principios. La aprobación fue general: no se pronunció principio por principio.
