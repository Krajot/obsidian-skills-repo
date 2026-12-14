# Criterios de ahorro (detalle)

## Conceptos (autocontenido)

- **Liquidez**: disponer del dinero sin penalización (inmediata / penalizada).
- **Rentabilidad (TIN)**: tipo de interés nominal anual de la demo; no incluye
  comisiones ni impuestos salvo indicación en el dato.
- **Riesgo**: escala educativa 1=bajo, 2=medio, 3=alto.
- **Horizonte/plazo**: debe encajar con cuándo necesita el dinero el cliente.

## Perfil de ranking

Usar perfil `ahorro` de `config/criterios.yaml` (versionado). Criterios por defecto:
rentabilidad (max, peso 0.5), plazo (min, 0.3), riesgo (min, 0.2). Filtros:
`categoria=ahorro`, `disponible=true`, `importe_minimo_eur <= 10000`.
Valores ausentes: se excluyen y se reportan (nunca silencio).

## Más información (complemento)

- Normativa/folletos oficiales del producto: no incluidos en esta demo. Consultar
  la fuente interna del equipo cuando exista (complemento, fecha de consulta a
  registrar en el frontmatter). La skill funciona sin este enlace.
