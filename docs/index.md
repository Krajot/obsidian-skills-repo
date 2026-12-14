# Índice de la vault

Esta carpeta (`docs/`) se puede abrir como **vault de Obsidian** y también se lee
directamente en GitHub. Es documentación de apoyo: las skills están en `skills/`
y su fuente de verdad es el repositorio git.

## Empezar

1. [Cómo actualizar las skills](como-actualizar.md) — el flujo de cada día.
2. [Gestión de datos](gestion-de-datos.md) — qué va al repo y qué se queda en Drive.
3. [Integración con Gemini](gemini-integracion.md) — **leer antes de instalar**:
   incluye lo verificado y lo que falta confirmar con el equipo.

## Colaborar

- [[como-anadir-una-skill]] — guía para personas no técnicas, paso a paso.
- [[gestion-de-datos]] — reglas de datos, `config.yaml` y sintéticos.
- [[como-actualizar]] — actualizar skills, pesos y documentación.
- [[gemini-integracion|Gemini: verificado vs. supuesto]].
- [[glosario-bancario]] — términos usados en las skills.

## Principios de la demo

- Git es la fuente de verdad: una carpeta por skill con `SKILL.md`.
- Los datos se referencian por clave de configuración, nunca por ruta fija.
- El ranking lo calcula `scripts/rank_options.py`; el asistente solo lo explica.
- Todo el contenido es **sintético y educativo**: no es asesoramiento financiero.
- Sin RAG ni índice vectorial mientras el corpus sea pequeño;
  [[gestion-de-datos#Cuándo reevaluar RAG|cuándo reevaluarlo]].
