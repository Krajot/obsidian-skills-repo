# Datos: catalogo_productos

Fichero `data.catalogo_productos` (demo: `data/sample/catalogo_productos.csv`).
Usado solo como **contexto de producto** (no para decisiones automáticas).

| Columna | Significado | Unidad / valores | Notas |
|---|---|---|---|
| `producto_id` | Identificador | texto | |
| `nombre` | Nombre | texto | sintético |
| `categoria` | Familia | ahorro/hipoteca | |
| `tipo` | Subtipo | cuenta/deposito/... | |
| `plazo_meses` | Plazo | meses | contexto |
| `tin_anual_pct` | TIN | % | puede faltar |
| `riesgo_nivel` | Riesgo educativo | 1-3 | orientativo, no oficial |
| `importe_minimo_eur` | Importe mínimo | EUR | contexto |
| `liquidez` | Disponibilidad | texto | |
| `disponible` | Comercializable | true/false | |
| `notas` | Observación | texto | |

**Vigencia**: sintético, 2026-01-31. **Fuente**: demo interna.
