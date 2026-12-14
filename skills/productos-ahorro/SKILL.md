---
name: productos-ahorro
description: Compara y ranquea productos de ahorro (cuentas, depósitos, fondos conservadores) con criterios configurables de rentabilidad, liquidez y riesgo; usa el catálogo y los tipos de interés configurados.
---

# Productos de ahorro

Ayuda a un banquero a **explicar y comparar** productos de ahorro de un catálogo
sintético. El ranking lo calcula un script determinista; el asistente lo presenta.

## Cuándo usar esta skill

- Un cliente pregunta qué producto de ahorro encaja mejor con un objetivo y un plazo.
- Hay que comparar varias opciones y justificar el orden con criterios explícitos.
- Hay que explicar la diferencia entre disponibilidad inmediata, plazo fijo y riesgo.

No usar para recomendar productos de inversión complejos, para abrir productos ni
para calcular rentabilidades futuras garantizadas.

## Información clave

- **Liquidez**: capacidad de disponer del dinero sin penalización. Una cuenta a la
  vista suele ser líquida; un depósito a plazo puede penalizar la cancelación.
- **Rentabilidad**: en la demo se aproxima con el tipo de interés anual (TIN) del
  producto. No incluye comisiones ni impuestos salvo que el catálogo lo indique.
- **Riesgo**: escala educativa (bajo, medio, alto). Los productos conservadores de
  la demo se consideran de riesgo bajo o medio.
- **Horizonte**: el plazo del producto debe ser compatible con el objetivo del
  cliente; un plazo mayor no es mejor si el cliente necesita el dinero antes.
- **Diversificación**: repartir el ahorro entre liquidez y plazo reduce la
  dependencia de una sola decisión.

## Fuentes de datos

| Clave | Contenido | Uso en esta skill |
|---|---|---|
| `data.catalogo_productos` | Catálogo sintético: id, nombre, tipo, plazo, riesgo, importe mínimo, disponibilidad | Filtrar y ranquear opciones |
| `data.tipos_interes` | Tipos de interés sintéticos por producto y fecha | Aportar contexto de rentabilidad |

Los ficheros se resuelven desde `config.yaml` (`data.base_path`). No uses rutas fijas.

Para obtener el ranking:

```bash
python scripts/rank_options.py --dataset catalogo_productos --json
```

Pesos y filtros: `config/criterios.yaml`. Si el cliente cambia sus prioridades,
propón el cambio de pesos como una decisión explícita, no lo improvises.

## Formato de respuesta esperado

1. Una frase con el objetivo y las restricciones indicadas por el cliente.
2. Tabla del **top 3** con: posición, producto, puntuación total, desglose por
   criterio y motivos de exclusión de los descartados.
3. Explicación de **por qué** una opción queda por encima de otra, citando los
   criterios y pesos usados y la fecha de los datos.
4. Avisos: qué información falta y qué preguntas harían falta para afinar.

Presenta el resultado del script **sin reordenar ni recalcular**. Si detectas un
error en los datos, indícalo en lugar de corregirlo por tu cuenta.

## Límites y avisos

- Información **de ejemplo con datos sintéticos**; no constituye asesoramiento
  financiero. No prometas rentabilidades ni garantices disponibilidad.
- No inventes productos, tipos ni condiciones que no estén en los datos.
- No sustituyas la ficha oficial del producto ni la evaluación de idoneidad.
- Deriva a un especialista si hay dudas fiscales, de garantías o de protección de datos.
