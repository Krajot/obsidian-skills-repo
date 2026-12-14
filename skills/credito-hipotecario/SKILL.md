---
name: credito-hipotecario
description: Explica conceptos básicos de crédito hipotecario, estima la carga de una cuota con tipos sintéticos y compara ofertas del catálogo usando criterios configurables.
---

# Crédito hipotecario

Apoya la conversación sobre financiación de vivienda con conceptos educativos y una
comparación reproducible de ofertas sintéticas.

## Cuándo usar esta skill

- Hay que explicar tipos fijos, variables y mixtos, y cómo afectan a la cuota.
- Hay que comparar varias ofertas hipotecarias del catálogo con criterios explícitos.
- Hay que estimar la cuota de una hipoteca con un capital, plazo y tipo dados.

No usar para aprobar operaciones, valorar inmuebles ni dar asesoramiento fiscal.

## Información clave

- **Capital**: importe financiado. La entrada reduce el capital y suele mejorar las
  condiciones, pero no siempre el tipo.
- **Plazo**: a más plazo, cuota menor pero más intereses totales.
- **Tipo fijo**: cuota estable; protege de subidas pero suele ser más caro al inicio.
- **Tipo variable**: referencia + diferencial; la cuota cambia con el índice.
- **Tipo mixto**: periodo inicial fijo y después variable.
- **Ratio de esfuerzo**: cuota mensual / ingresos netos. En la demo se usa como
  referencia educativa; los umbrales reales dependen de la entidad y la normativa.
- **Costes adicionales**: tasación, seguros, comisiones y gastos de formalización
  deben sumarse al coste total, no solo al tipo.

La cuota se estima con la fórmula francesa (sistema de amortización francés):

`cuota = capital * i / (1 - (1 + i)^-n)`, con `i` = tipo mensual y `n` = meses.

## Fuentes de datos

| Clave | Contenido | Uso en esta skill |
|---|---|---|
| `data.tipos_interes` | Tipos sintéticos por producto y fecha | Comparar coste relativo |
| `data.catalogo_productos` | Ofertas sintéticas: plazo, tipo, riesgo, importe mínimo | Filtrar y ranquear ofertas |

Ambas claves se resuelven desde `config.yaml`; no uses rutas fijas.

Para comparar ofertas:

```bash
python scripts/rank_options.py --dataset catalogo_productos --json
```

Los pesos (por ejemplo, menor tipo mejor y menor plazo mejor) están en
`config/criterios.yaml` y quedan versionados en git.

## Formato de respuesta esperado

1. Datos de partida: capital, plazo, tipo y supuestos usados.
2. Estimación de cuota mensual e intereses totales, indicando que es una simulación.
3. Tabla del top 3 con puntuación y **desglose por criterio**.
4. Comparación cualitativa fijo vs. variable y riesgos para el cliente.
5. Siguientes pasos y documentación que habría que revisar.

Presenta el ranking **tal como lo devuelve el script**: no reordenes, no recalcules y
cita criterios, pesos y fecha de los datos.

## Límites y avisos

- Información **de ejemplo con datos sintéticos**; no constituye asesoramiento
  financiero ni una oferta vinculante.
- La simulación no incluye todos los costes ni la evaluación de solvencia.
- No inventes tipos, ofertas ni condiciones fuera de los datos configurados.
- Deriva a un especialista para casos con avales, segunda vivienda o dudas legales.
