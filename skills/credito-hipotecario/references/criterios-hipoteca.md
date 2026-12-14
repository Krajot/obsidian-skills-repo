# Criterios de hipoteca (detalle)

## Conceptos (autocontenido)

- **Capital**: importe financiado. **Plazo**: meses; más plazo = cuota menor pero más intereses.
- **Tipo fijo**: cuota estable. **Variable**: referencia + diferencial (cambia). **Mixto**: tramo fijo y luego variable.
- **TIN**: tipo nominal anual (demo). No incluye todos los costes (TAE, comisiones, seguros, tasación).
- **Ratio de esfuerzo**: cuota / ingresos netos (referencia educativa; umbral real depende de política).

## Perfil de ranking

Perfil `hipotecas` de `config/criterios.yaml`: coste/TIN (min, 0.6), plazo (min, 0.2),
riesgo (min, 0.2). Filtros: `categoria=hipoteca`, `disponible=true`. Ausentes: excluir y reportar.

## Más información (complemento)

- Condiciones oficiales/FEIN reales: no incluidas en esta demo. Si el equipo aporta
  una fuente interna, registrarla en `fuentes` con fecha de consulta. La skill
  funciona sin ese enlace.
