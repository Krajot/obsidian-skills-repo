---
name: nombre-de-la-skill
description: Una o dos frases: qué hace y cuándo usarla (incluye palabras que diría un usuario).
responsable: nombre o equipo
ultima_revision: 2026-12-14
revisar_antes_de: 2027-06-14
fuentes: []        # ej: [{titulo: "...", url_o_ruta: "...", consultada: "2026-12-14"}]
datos: []          # claves de config.yaml, ej: [catalogo_productos]
---

# Nombre de la skill

> Plantilla. Copia esta carpeta a `skills/<nombre>/`, rellena el frontmatter y
> cada sección. El detalle va en `references/`. Borra estas notas.

## Cuándo usar esta skill

(2-3 frases: qué preguntas resuelve y cuáles quedan fuera.)

## Pasos / criterios

1. (Qué debe comprobar el asistente antes de responder.)
2. (Criterios de decisión. Si hay ranking, indicar que se ejecuta el script.)
3. (Qué debe citar en la respuesta: criterios, pesos, fecha de datos.)

## Fuentes de datos

Referencia datos por **clave de configuración**, nunca por ruta fija.

| Clave | Contenido | Uso |
|---|---|---|
| `data.<clave>` | (qué contiene) | (para qué se usa) |

Detalle de columnas: ver `references/datos-<clave>.md`.

## Formato de respuesta esperado

- (Estructura, tabla, unidades, cómo citar fuente/fecha.)
- Si hay ranking: mostrar tabla con desglose y no reordenar ni recalcular.

## Límites y avisos

- Información **de ejemplo, con datos sintéticos**; no constituye asesoramiento
  financiero, legal ni fiscal.
- (Qué no debe hacer el asistente. Cuándo derivar a una persona.)

## Más información

(Solo complementos externos, con fecha de consulta. La skill debe funcionar sin esto.)
