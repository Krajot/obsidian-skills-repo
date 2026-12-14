---
name: nombre-de-la-skill
description: Describe en una frase qué hace la skill y cuándo debe usarse. Incluye palabras clave que ayuden a decidir si aplica.
---

# Nombre de la skill

> Plantilla. Copia esta carpeta a `skills/<nombre>/`, renombra el frontmatter y
> rellena cada sección. Borra las notas entre paréntesis.

## Cuándo usar esta skill

(Explica en 2-3 frases qué preguntas resuelve y cuáles quedan fuera. Si hay otra
skill más adecuada para un caso, dilo aquí.)

## Información clave

(Conocimiento estable del dominio: definiciones, criterios, pasos, excepciones.
Prioriza información que no cambie cada mes. Si algo cambia con frecuencia, debe
venir de los datos, no de este texto.)

## Fuentes de datos

Referencia los datos por **clave de configuración**, nunca por ruta fija. Las rutas
las resuelve `config.yaml` en cada máquina.

| Clave | Contenido | Uso en esta skill |
|---|---|---|
| `data.<clave>` | (qué contiene) | (para qué se usa) |

Si la skill produce un ranking, se obtiene **ejecutando** el script, no calculándolo
el asistente:

```bash
python scripts/rank_options.py --dataset <clave_dataset> --json
```

Los criterios y pesos están en `config/criterios.yaml` (versionado en git).

## Formato de respuesta esperado

(Plantilla de salida: secciones, tablas, nivel de detalle, unidades, moneda, cómo
citar la fuente de datos y la fecha de los mismos.)

## Límites y avisos

- La información de este repositorio es **de ejemplo, con datos sintéticos**, y no
  constituye asesoramiento financiero, legal ni fiscal.
- (Qué no debe hacer el asistente: inventar datos, decidir por el cliente, etc.)
- (Cuándo derivar a una persona o a una fuente oficial.)
