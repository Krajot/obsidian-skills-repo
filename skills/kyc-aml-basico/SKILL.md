---
name: kyc-aml-basico
description: Resume conceptos básicos de KYC/AML y orienta el nivel de diligencia según el tipo de producto del catálogo; no automatiza decisiones ni sustituye a cumplimiento.
responsable: Equipo de Cumplimiento (demo)
ultima_revision: 2026-12-14
revisar_antes_de: 2027-06-14
fuentes:
  - titulo: Catálogo sintético del repo (contexto de producto)
    url_o_ruta: data/sample/catalogo_productos.csv
    consultada: "2026-12-14"
datos:
  - catalogo_productos
---

# KYC y AML básico

Skill autocontenida y educativa sobre debida diligencia del cliente. No decide
sobre clientes reales ni sustituye procedimientos internos.

## Cuándo usar esta skill

- Explicar por qué se piden documentos (KYC) y qué es el enfoque basado en riesgo.
- Orientar el nivel de diligencia (simplificada/estándar/reforzada) por tipo de producto.
- Preparar preguntas sobre origen de fondos y señales de alerta.

No usar para aprobar altas, cerrar alertas ni interpretar normativa vigente.

## Pasos / criterios

1. Resumir el caso (producto, perfil declarado, señales observadas) sin datos personales reales.
2. Verificar que el catálogo es legible: `python scripts/load_data.py --check`.
3. Identificar tipo de producto en `data.catalogo_productos` (solo contexto).
4. Clasificar diligencia **orientativa** con la matriz de `references/criterios-kyc.md`.
5. Separar hechos de interpretaciones; listar documentación/preguntas pendientes.
6. Indicar cuándo escalar a cumplimiento. **No hay ranking automático** en esta skill.

## Fuentes de datos

| Clave | Contenido | Uso |
|---|---|---|
| `data.catalogo_productos` | Catálogo sintético (tipo/riesgo educativo) | Contexto del producto |

Rutas resueltas desde `config.yaml`; nunca rutas fijas. Detalle columnas:
`references/datos-catalogo-productos.md`.

## Formato de respuesta esperado

1. Resumen del caso (2-3 líneas).
2. Nivel de diligencia orientativo y motivos.
3. Documentación/preguntas recomendadas.
4. Señales de alerta (hechos vs. interpretación).
5. Derivación a cumplimiento cuando aplique.

## Límites y avisos

- Información **de ejemplo con datos sintéticos**; no constituye asesoramiento
  financiero, legal ni de cumplimiento normativo.
- No tomar decisiones sobre clientes reales ni sustituir procedimientos internos.
- No solicitar ni pegar datos personales reales.
- Ante duda normativa u operación concreta: derivar a cumplimiento.
