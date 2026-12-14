---
name: credito-hipotecario
description: Explica conceptos básicos de hipotecas, estima cuotas con la fórmula francesa y compara ofertas del catálogo usando un ranking determinista por criterios versionados.
responsable: Equipo de Riesgo/Producto (demo)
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

# Crédito hipotecario

Skill autocontenida para comparar ofertas hipotecarias sintéticas y explicar la
decisión. El ranking lo calcula un script; el asistente no reordena ni recalcula.

## Cuándo usar esta skill

- Explicar diferencias entre hipoteca fija, variable y mixta.
- Comparar ofertas del catálogo con criterios explícitos.
- Estimar una cuota orientativa (simulación).

No usar para aprobar operaciones, valorar inmuebles ni dar asesoramiento fiscal.

## Pasos / criterios

1. Recoger datos de partida: capital, plazo, tipo, ingresos (si los hay).
2. Estimar cuota con fórmula francesa: `cuota = C * i / (1 - (1+i)^-n)` (i mensual, n meses).
   Indicar que es simulación, sin todos los costes.
3. Verificar datos: `python scripts/load_data.py --check`.
4. Obtener ranking determinista:
   ```bash
   python scripts/rank_options.py --profile hipotecas --json
   ```
5. Presentar top 3 con desglose por criterio y excluidos con motivo.
6. Citar criterios, pesos (`config/criterios.yaml`) y fecha de los datos. No
   reordenar ni recalcular.

Detalle: `references/criterios-hipoteca.md`, `references/datos-catalogo-productos.md`.

## Fuentes de datos

| Clave | Contenido | Uso |
|---|---|---|
| `data.catalogo_productos` | Ofertas sintéticas (tipo, plazo, TIN, riesgo, mínimo) | Filtrar y ranquear |
| `data.tipos_interes` | Tipos sintéticos por producto/fecha | Contexto de coste |

Rutas resueltas desde `config.yaml`; nunca rutas fijas.

## Formato de respuesta esperado

1. Supuestos (capital/plazo/tipo) y cuota estimada (simulación).
2. Tabla top 3 con puntos y desglose por criterio + excluidos.
3. Comparación cualitativa (fijo/variable/mixto) y riesgos.
4. Criterios/pesos/fecha citados; preguntas pendientes.

## Límites y avisos

- Información **de ejemplo con datos sintéticos**; no constituye asesoramiento
  financiero ni oferta vinculante.
- No incluye todos los costes ni evaluación de solvencia.
- No inventar tipos ni condiciones fuera de los datos.
- Derivar a especialista en casos con avales, segunda vivienda o dudas legales.
