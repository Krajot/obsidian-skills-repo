# Datos: catalogo_productos

Fichero `data.catalogo_productos` (demo: `data/sample/catalogo_productos.csv`).

| Columna | Significado | Unidad / valores | Notas |
|---|---|---|---|
| `producto_id` | Identificador | texto | único |
| `nombre` | Nombre de oferta | texto | sintético |
| `categoria` | Familia | `ahorro`/`hipoteca` | filtro |
| `tipo` | Subtipo | fija/variable/mixta/... | |
| `plazo_meses` | Plazo | meses | |
| `tin_anual_pct` | TIN | % | puede faltar |
| `riesgo_nivel` | Riesgo educativo | 1-3 | no oficial |
| `importe_minimo_eur` | Importe mínimo | EUR | |
| `liquidez` | Disponibilidad | texto | `no_aplica` en hipotecas |
| `disponible` | Comercializable | true/false | |
| `notas` | Observación | texto | |

**Vigencia**: sintético, 2026-01-31. **Fuente**: demo interna.
