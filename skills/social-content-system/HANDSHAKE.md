# HANDSHAKE — social-content-system

> Estado vivo. Se lee en el Paso 0 antes de actuar y se actualiza cuando algo cambia.
> Si este archivo contradice lo que "sabes" de una herramienta, manda este archivo.

| Campo | Valor |
|---|---|
| Versión | 0.1.0, **sin probar** |
| Última actualización | 2026-12-26 por guille |
| Skill principal / padre | ninguna (hermana de `seo-content-system`) |
| Llama a | `seo-content-system`, `contenido-sin-slop` (obligatoria), `buffer-social-post`, `direct-visual-design`, `video-editing-ai-agent`, `video-aprender`, `rea-reverse-engineer`, `handoff-handshake-ia` |
| La llaman | `seo-content-system`, `contenido-sin-slop` y `buffer-social-post` la enlazan; `direct-visual-design` y `video-editing-ai-agent`, pendiente |

## Herramientas y su estado verificado

| Herramienta / MCP | Estado | Verificado el | Notas |
|---|---|---|---|
| Search Console, propiedades de plataforma | sin probar | — | Documentación oficial leída el 2026-12-26; ninguna cuenta conectada |
| `gsc_solo_lectura.mjs` (de `seo-content-system`) con una propiedad de red social | sin probar | — | No consta si la API las devuelve |
| `kwr_expandir.py` y `kwr_limpiar.py` con frases de redes | verificado con datos inventados | 2026-12-26 | Limpiar funde las repetidas: contar las veces antes |
| YouTube Studio, TikTok Creator Search Insights, Pinterest Trends | sin probar | — | Solo documentación; disponibilidad por país sin confirmar |
| Plantillas CSV | sin probar | — | Encabezados listos; no se han usado ni abierto en Excel |

Estados: `verificado` · `falla` · `sin probar` · `no aplica en Mac/Windows`.

## Capacidades confirmadas

- Ninguna en un trabajo real.

## Pendientes abiertos

- [ ] Probar 90 días con un caso: medir si el cruce búsqueda × señal social acierta más que elegir temas a ojo.
- [ ] Probar el flujo artículo → redes → artículo con un artículo ya publicado.
- [ ] Completar en `direct-visual-design` y `video-editing-ai-agent` sus lados del mapa (filas 13 a 18, 20 a 22 y 32 de `shared/conexiones-skills.md`).
- [ ] Releer los términos de TikTok al entrar la versión del 14-ene-2027 (cambia la regla de consulta a mano).
- [ ] Verificar en una cuenta: enlace del perfil de TikTok, enlaces de Facebook y X, Meta One y Creator Search Insights en el país del dueño.
- [ ] Revisar `references/08-fuentes.md` cada tres meses.

## Límites conocidos

- No hay fuente gratis con volumen exacto de búsquedas dentro de una red.
- No se puede atribuir una venta ni una visita del enlace del perfil a una pieza concreta con certeza.
- Los umbrales y repartos marcados [P] o [V] son hipótesis.
