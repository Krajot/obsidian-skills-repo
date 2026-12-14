# Datos: catalogo_productos

Descripción de columnas del fichero configurado como `data.catalogo_productos`
(`data/sample/catalogo_productos.csv` en la demo).

| Columna | Significado | Unidad / valores | Notas |
|---|---|---|---|
| `producto_id` | Identificador estable | texto (P001...) | clave única |
| `nombre` | Nombre comercial de ejemplo | texto | sintético |
| `categoria` | Familia | `ahorro` / `hipoteca` | usado por filtros |
| `tipo` | Subtipo | cuenta/deposito/fondo/fija/variable/mixta | |
| `plazo_meses` | Plazo contractual | meses (0 = sin plazo) | 0 en cuentas vista |
| `tin_anual_pct` | Tipo de interés nominal anual | % | puede estar vacío |
| `riesgo_nivel` | Riesgo educativo | 1 bajo, 2 medio, 3 alto | no es rating oficial |
| `importe_minimo_eur` | Importe mínimo de contratación | EUR | 0 si no aplica |
| `liquidez` | Disponibilidad | inmediata/penalizada/no_aplica | |
| `disponible` | Comercializable | true/false | filtra cerrados |
| `notas` | Observación | texto | explica casos especiales |

**Vigencia de los datos**: sintéticos, válidos desde 2026-01-31 (demo).
**Fuente**: generado para esta demo; no representa productos reales.
**Valores ausentes**: `tin_anual_pct` puede faltar; el ranking lo excluye/penaliza
según `config/criterios.yaml` y lo reporta.
