# Glosario bancario (de la demo)

Términos usados en las skills. Definiciones **educativas y genéricas**; para
casos reales prevalecen la normativa y los procedimientos de cada entidad.
Volver al [[index|índice]].

## Operación y conocimiento

- **Skill**: carpeta con `SKILL.md` que agrupa instrucciones para una tarea.
  En este repo, una carpeta por skill; ver [[como-anadir-una-skill]].
- **Dato sintético**: dato inventado para la demo. No corresponde a ningún
  banco ni cliente. Ver [[gestion-de-datos]].
- **Ranking determinista**: orden calculado por `scripts/rank_options.py` con
  los mismos datos y pesos; siempre reproducible y explicable.

## Crédito hipotecario

- **Hipoteca fija**: tipo de interés constante durante el plazo acordado.
- **Hipoteca variable**: tipo revisable según un índice de referencia más un
  diferencial; la cuota puede cambiar.
- **Hipoteca mixta**: periodo inicial a tipo fijo y resto a tipo variable.
- **Capital**: importe financiado; suele ser el precio menos la entrada.
- **Cuota**: pago periódico. La demo usa el sistema francés de amortización.
- **Ratio de esfuerzo**: cuota mensual dividida entre ingresos netos; mide
  aproximadamente cuánto pesa la deuda en el presupuesto.
- **TIN**: tipo de interés nominal anual. No incluye todos los costes.
- **TAE**: tipo anual equivalente; incorpora comisiones y otros costes. En la
  demo solo hay TIN; no se calcula TAE.

## Ahorro

- **Liquidez**: facilidad para recuperar el dinero sin penalización.
- **Depósito a plazo**: dinero inmovilizado durante un periodo a cambio de un
  tipo pactado; la cancelación anticipada puede penalizarse.
- **Riesgo (escala de la demo)**: 1 bajo, 2 medio, 3 alto. Es una etiqueta
  educativa del catálogo sintético, no una calificación oficial.
- **Horizonte temporal**: momento en que el cliente necesita el dinero; debe
  encajar con el plazo del producto.

## KYC / AML

- **KYC (Know Your Customer)**: identificar y verificar al cliente y entender
  la relación de negocio.
- **AML (Anti-Money Laundering)**: conjunto de medidas para prevenir el
  blanqueo de capitales y la financiación del terrorismo.
- **CDD / debida diligencia**: proceso de identificación y conocimiento del
  cliente; puede ser simplificada, estándar o reforzada según el riesgo.
- **Titular real**: persona física que controla una entidad o en cuyo beneficio
  se realiza la operación.
- **Origen de fondos**: procedencia del dinero de una operación concreta.
- **Señal de alerta**: indicio que merece revisión humana; por sí sola no
  demuestra una irregularidad.

Relacionado: [[como-anadir-una-skill]], [[como-actualizar]],
[[gemini-integracion]].
