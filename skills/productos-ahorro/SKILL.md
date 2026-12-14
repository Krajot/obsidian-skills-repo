---
name: productos-ahorro
description: Compara y ranquea productos de ahorro (cuentas, depósitos, fondos conservadores) con criterios configurables de rentabilidad, liquidez y riesgo; usa el catálogo y los tipos de interés configurados.
responsable: Equipo de Producto (demo)
ultima_revision: 2026-12-14
revisar_antes_de: 2027-06-14
fuentes:
  - titulo: Catálogo y tipos sintéticos del repo
    url_o_ruta: data/sample/catalogo_productos.csv
    consultada: "2026-12-14"
datos:
  - catalogo_productos
  - tipos_interes
---

# Productos de ahorro

Skill autocontenida para comparar productos de ahorro del catálogo sintético. El
ranking lo calcula un script determinista; el asistente lo presenta y explica.

## Cuándo usar esta skill

- El cliente quiere comparar opciones de ahorro por objetivo/plazo.
- Hay que justificar un orden con criterios explícitos (rentabilidad, plazo, riesgo).
- Hay que explicar liquidez, plazo y riesgo de forma educativa.

No usar para inversión compleja, apertura de productos ni promesas de rentabilidad.

## Pasos / criterios

1. Confirmar objetivo, horizonte y restricciones (importe mínimo, liquidez).
2. Verificar datos: `python scripts/load_data.py --check`.
3. Obtener ranking (no calcularlo a mano):
   ```bash
   python scripts/rank_options.py --profile ahorro --json
   ```
4. Presentar top 3 con desglose por criterio y listar excluidos con motivo.
5. Explicar por qué una opción supera a otra citando criterios, pesos y fecha de datos.
6. Si cambian prioridades del cliente, proponer cambio de pesos en
   `config/criterios.yaml` (queda en git), no improvisar.

Detalle de criterios y columnas: `references/criterios-ahorro.md` y
`references/datos-catalogo-productos.md`.

## Fuentes de datos

| Clave | Contenido | Uso |
|---|---|---|
| `data.catalogo_productos` | Catálogo sintético (tipo, plazo, TIN, riesgo, mínimo, disponibilidad) | Filtrar y ranquear |
| `data.tipos_interes` | Tipos sintéticos por producto/fecha | Contexto de rentabilidad |

Rutas resueltas desde `config.yaml`; nunca rutas fijas.

## Formato de respuesta esperado

1. Objetivo y restricciones del cliente.
2. Tabla top 3: posición, producto, puntos, desglose por criterio.
3. Excluidos y motivo explícito.
4. Explicación comparativa + criterios/pesos/fecha citados.
5. Preguntas pendientes (no inventar datos).

## Límites y avisos

- Información **de ejemplo con datos sintéticos**; no constituye asesoramiento
  financiero. No prometer rentabilidades ni garantizar disponibilidad.
- No inventar productos, tipos ni condiciones fuera de los datos.
- No sustituir la ficha oficial del producto ni la evaluación de idoneidad.
- Derivar a especialista ante dudas fiscales, de garantías o de protección de datos.
