# HANDOFF — social-content-system

> Traspaso entre sesiones y personas: qué es la skill, cómo se instala, qué se decidió y qué se aprendió
> en cada trabajo. Estado vivo (versión, herramientas, pendientes) → `HANDSHAKE.md`.

## 1. Qué es y cuándo se usa

Método de contenido para redes: estrategia, temas, ganchos, comunidad, venta y medición, para marca personal y clientes. Hermana de `seo-content-system`: sirven por separado o unidas (artículo → redes → artículo). No publica, diseña ni edita: llama a la skill dueña. Toda pieza pasa por `contenido-sin-slop`.

## 2. Instalación y dependencias

- Viene con el repo gui-skills (`tools/install.ps1` / `tools/install.sh`); no se copia a mano.
- Sin scripts ni programas propios. Usa las demás skills del repo según `shared/conexiones-skills.md`.

## 3. Decisiones vigentes

| Fecha | Decisión | Quién la aprobó | Por qué |
|---|---|---|---|
| 2026-12-26 | Todo contenido de redes pasa por `contenido-sin-slop`, con registro | el mantenedor (lo pidió) | Una revisión sin evidencia no se puede comprobar |
| 2026-12-26 | Tres modos: solo SEO, solo redes, unidas | el mantenedor (lo pidió) | Escribe artículos y saca de ellos videos que llevan al artículo |
| 2026-12-26 | SEO define intención y etapa; aquí solo se añade el trabajo de la pieza (atraer, conectar, vender) | propuesta, pendiente de su visto bueno | Dos taxonomías de etapa se confundirían |
| 2026-12-26 | Lo que viene solo de videos de formación es hipótesis | el mantenedor (regla del encargo) | Ninguno muestra datos comparables |

## 4. Registro de trabajos

> Una entrada por trabajo terminado o implementado y aprobado. Solo se agregan entradas al final; las
> correcciones van como entrada nueva. Casos solo con código `caso-<tipo>-<NN>`. Formato:
> `templates/entrada-de-trabajo.md`. Se escribe con `tools/log_job.py`.

<!-- registro:inicio -->

### 2026-12-26 · banco-pruebas-redes-sociales · guille

- **Qué se hizo:** 0.1.0, skill nueva: estrategia en pasos, ganchos, comunidad, venta, artículo a redes y vuelta, puerta anti-slop por huella de toda la pieza
- **Salió bien:** Buscar primero las coincidencias entre skills y pedir una segunda revisión a otra IA encontró conexiones anotadas que no existían
- **Salió mal / incidencia:** Sin probar en un caso real; la puerta de la primera versión dejaba cambiar medios después de aprobar el texto
- **Regla candidata:** ninguna
- **Herramientas:** no indicadas

<!-- registro:fin -->

## 5. Reglas candidatas (sin aprobar)

| Regla | Visto en (casos) | Estado |
|---|---|---|
