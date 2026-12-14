---
name: kyc-aml-basico
description: Resume conceptos básicos de KYC y prevención de blanqueo de capitales (AML), y ayuda a clasificar el nivel de diligencia según el tipo de producto del catálogo.
---

# KYC y AML básico

Explica, con fines educativos, qué es la debida diligencia del cliente y cómo el tipo
de producto puede influir en el nivel de revisión. No sustituye los procedimientos
internos ni la normativa aplicable.

## Cuándo usar esta skill

- Hay que explicar por qué se piden determinados documentos a un cliente.
- Hay que decidir qué nivel de diligencia (simplificada, estándar o reforzada)
  corresponde de forma orientativa a un tipo de producto.
- Hay que preparar preguntas de calidad sobre origen de fondos u operativa.

No usar para aprobar altas, cerrar alertas, decidir sobre personas concretas ni
interpretar normativa vigente sin revisión del área de cumplimiento.

## Información clave

- **KYC (Know Your Customer)**: identificar al cliente, verificar su identidad y
  entender la relación de negocio.
- **Debida diligencia (CDD)**: medidas estándar de identificación y seguimiento.
  Puede ser **simplificada** (riesgo bajo) o **reforzada** (mayor riesgo).
- **Titular real**: persona física que controla una entidad o en cuyo beneficio se
  opera. En la demo se menciona como concepto; no hay datos de personas reales.
- **Origen de fondos vs. origen del patrimonio**: de dónde vienen los fondos de una
  operación concreta frente al patrimonio acumulado.
- **Señales de alerta**: operativas fraccionadas, prisa anómala, incongruencia entre
  perfil y actividad, uso de terceros no justificado.
- **Enfoque basado en riesgo**: a mayor riesgo, más verificación y seguimiento.
- **Principio de no tipología**: ningún producto es seguro o sospechoso por sí mismo;
  el contexto y el perfil determinan el riesgo.

## Fuentes de datos

| Clave | Contenido | Uso en esta skill |
|---|---|---|
| `data.catalogo_productos` | Catálogo sintético con tipo de producto y nivel de riesgo educativo | Orientar el nivel de diligencia por tipo de producto |

La ruta se resuelve desde `config.yaml`; no uses rutas fijas.

Procedimiento orientativo de esta demo:

```bash
python scripts/load_data.py --check   # confirma que el catálogo se puede leer
```

No hay ranking en esta skill: la clasificación de riesgo de un cliente **no** se
automatiza con un script en esta fase y requiere criterio humano.

## Formato de respuesta esperado

1. Resumen del caso en 2-3 líneas (producto, perfil declarado, señales observadas).
2. Nivel de diligencia **orientativo** y motivos.
3. Documentación o preguntas adicionales recomendadas.
4. Señales de alerta detectadas, separando hechos de interpretaciones.
5. Derivación: cuándo debe intervenir cumplimiento.

## Límites y avisos

- Información **de ejemplo con datos sintéticos**; no constituye asesoramiento
  financiero, legal ni de cumplimiento normativo.
- No tomes decisiones sobre clientes reales ni sustituyas los procedimientos internos.
- No solicites ni pegues datos personales reales en el repositorio o en el chat.
- Ante cualquier duda de normativa o de una operación concreta, deriva a cumplimiento.
