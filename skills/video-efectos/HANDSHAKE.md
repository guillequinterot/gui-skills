# HANDSHAKE — video-efectos

> Estado vivo. Se lee en el Paso 0 antes de actuar y se actualiza cuando algo cambia.
> Si este archivo contradice lo que "sabes" de una herramienta, manda este archivo.

| Campo | Valor |
|---|---|
| Versión | 1.0.0 (scripts en `video-editing-ai-agent` 1.7.0) |
| Última actualización | 2026-12-26 por guille |
| Skill principal / padre | `video-editing-ai-agent` |
| Llama a | `video-editing-ai-agent` (`sync_audit.py`) |
| La llaman | `video-editing-ai-agent` (sola, ante cualquier pieza de video que lo necesite) |

## Herramientas y su estado verificado

Verificado solo en el Windows 11 del mantenedor.

| Herramienta / MCP | Estado | Verificado el | Notas |
|---|---|---|---|
| `efectos.py` | verificado (selección y créditos, sin audio) | 2026-12-26 | No mezcla |
| `sync_audit.py` | verificado con audio sintético | 2026-11-08 | |

Estados: `verificado` · `falla` · `sin probar`.

## Capacidades confirmadas

- Elegir sin repetir toma y entregar créditos.

## Pendientes abiertos

- [ ] El usuario decide si se baja la muestra de 10 de `wyzowl/sfx-kit`.
- [ ] Usarlo en una pieza real y escuchar.

## Límites conocidos

- No oye. Sin ambientes de calle o agua en la biblioteca.
