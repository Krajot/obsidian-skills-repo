# Gestión de datos

## La regla: repo vs. Drive

| Tipo de dato | Dónde vive | Por qué |
|---|---|---|
| CSV pequeño y sintético (`data/sample/`) | En el repo | Cualquier persona puede clonar y probar la demo sin permisos extra |
| Excel, ficheros grandes o datos sensibles | Fuera del repo (Drive o red) | No inflan git y no se filtran credenciales ni datos de clientes |
| Rutas personales y credenciales | `config.yaml`, ignorado por git | Cada máquina tiene rutas distintas |
| Pesos, filtros y reglas de ranking | `config/criterios.yaml`, versionado | Cambiarlos debe dejar historial y revisión en git |

**Nunca** subas al repo: datos reales de clientes, contraseñas, tokens, rutas
absolutas ni ficheros de Excel con información confidencial. Todo lo incluido
en `data/sample/` es **sintético**: sirve para demostrar el mecanismo.

## Configurar tus datos

1. Copia `config.example.yaml` a `config.yaml`.
2. Ajusta `data.base_path` a tu carpeta (por ejemplo, la de Drive). Las rutas
   relativas se resuelven desde la raíz del repo.
3. Cambia los nombres de fichero si los tuyos se llaman distinto:

   ```yaml
   data:
     base_path: "C:/Users/tu-usuario/Drive/datos-banca"   # ejemplo Windows
     tipos_interes: "tipos_interes.xlsx"
     catalogo_productos: "catalogo_productos.csv"
   ```

4. Verifica:

   ```bash
   python scripts/load_data.py --check
   ```

El script avisa si usas `config.example.yaml` porque no existe `config.yaml`.
Soporta CSV con la biblioteca estándar y Excel (`.xlsx`, `.xlsm`, `.xls`) con
`pandas`/`openpyxl`, instalables desde `requirements.txt`.

## Cómo referencian las skills los datos

Las skills usan claves (`data.tipos_interes`, `data.catalogo_productos`), nunca
rutas. Así, el mismo `SKILL.md` sirve en el portátil de cada persona. Para
añadir una clave nueva, edita `config.example.yaml` y documenta la clave en la
skill; nadie necesita tocar el texto de la skill para cambiar de Drive.

## Valores ausentes y ranking

Los datos ausentes **nunca se tratan en silencio**:

- `missing_values: exclude` (por defecto): la opción se excluye y aparece en la
  lista “Excluidos” con el motivo.
- `missing_values: penalize`: se mantiene con 0 puntos en el criterio ausente.

La puntuación se explica con el desglose por criterio. Cambiar un peso en
`config/criterios.yaml` cambia el resultado de forma predecible y queda en el
diff de git. Detalles en [[como-actualizar]].

## Cuándo reevaluar RAG

En esta fase **no hay RAG, embeddings ni base vectorial**: el corpus es pequeño
y las skills se cargan completas. Reevaluar solo si:

- el volumen crece hasta decenas de skills o cientos de documentos; o
- baja la precisión de las respuestas aunque las skills estén bien escritas.

Antes de introducir RAG, agotar: mejorar descripciones, separar skills y usar
fuentes de datos externas. Cualquier cambio de arquitectura se documenta aquí y
en [[index|el índice]].
