# Plan: demo de repositorio de skills (git + docs en Obsidian)

## 1. Objetivo

Construir una **demo funcional** de cómo un equipo puede gestionar sus *skills* de conocimiento bancario con git como fuente de verdad, en lugar de compartir zips en Drive.

La demo debe demostrar que:

1. Las skills viven versionadas en un único repo, una carpeta por skill.
2. Los datos (Excel/CSV) se mantienen fuera de las skills y se referencian mediante configuración.
3. La documentación es markdown legible en GitHub y abrible como vault de Obsidian.
4. Un miembro del equipo puede instalar o actualizar las skills con un solo comando.

## 2. Contexto

- El equipo usa actualmente **Gemini**.
- Las skills hoy se distribuyen como **zips en un Drive compartido**.
- Las skills contienen principalmente **información y criterios sobre temas bancarios** (no tanto código). Se alimentan de ficheros Excel y CSV que están en el mismo Drive.
- Parte del equipo puede no ser técnica: la solución debe ser **simple**. Nada de infraestructura pesada.
- El objetivo es **ayudar a banqueros a tomar decisiones**, p. ej. **ranqueando opciones** (productos, ofertas, perfiles) según criterios. El volumen de documentos y datos es **pequeño**.

## 3. Decisiones de diseño (ya tomadas, no reabrir)

| Tema | Decisión |
|---|---|
| Fuente de verdad | Un repo git, rama `main`; PRs solo para cambios importantes |
| Formato de skill | Carpeta con `SKILL.md` (frontmatter `name` + `description`, y cuerpo con instrucciones) |
| Datos pequeños y no sensibles | CSV dentro del repo, en `data/sample/` |
| Datos grandes, Excel o sensibles | Fuera del repo (Drive); ruta definida en `config.yaml` local |
| Credenciales y rutas personales | Nunca en el repo; `config.yaml` en `.gitignore`, `config.example.yaml` versionado |
| Documentación | Carpeta `docs/` en markdown, compatible con Obsidian, sin hacerlo obligatorio |
| Herramientas extra | Sin Git LFS, DVC ni CI complejo en esta fase |
| RAG / índice vectorial | **No en esta fase.** El corpus es pequeño: las skills se cargan completas. Reevaluar solo si crece el volumen o baja la precisión |
| Rankings y cálculos | Los hace **código determinista** (`scripts/rank_options.py`), no el modelo. La skill indica cuándo invocarlo e interpreta el resultado |
| Criterios de ranking | Pesos y reglas en un fichero de config versionado (`config/criterios.yaml`), para que cambiarlos deje historial en git |

## 4. Restricciones

- **Usar solo datos sintéticos.** No presentarlos como datos reales de ningún banco y no pedir ni incluir información confidencial.
- Mantener todo **pequeño y legible**: pocos ficheros, scripts cortos y comentados.
- Los scripts deben funcionar en macOS, Linux y Windows (preferir Python 3 estándar; evitar dependencias salvo `pyyaml` y `pandas`/`openpyxl` si son necesarias).
- No asumir cómo carga Gemini las skills: **verificarlo en la documentación oficial** (ver tarea 10) antes de escribir el instalador, y dejar anotado lo que se confirmó y lo que no.

## 5. Estructura objetivo del repo

```
skills-repo/
├── README.md
├── plan.md                      ← este fichero
├── .gitignore                   ← incluye config.yaml
├── config.example.yaml
├── install.py                   ← instala/actualiza las skills en la ruta que use Gemini
├── skills/
│   ├── _template/
│   │   └── SKILL.md             ← plantilla para nuevas skills
│   ├── credito-hipotecario/
│   │   └── SKILL.md
│   ├── kyc-aml-basico/
│   │   └── SKILL.md
│   └── productos-ahorro/
│       └── SKILL.md
├── scripts/
│   ├── load_data.py             ← lee la ruta de datos desde config y carga CSV/Excel
│   └── rank_options.py          ← ranking determinista y explicable según criterios
├── config/
│   └── criterios.yaml           ← pesos, filtros y reglas de ranking (versionado)
├── tests/
│   └── test_rank_options.py     ← casos con resultado esperado
├── data/
│   └── sample/
│       ├── tipos_interes.csv
│       └── catalogo_productos.csv
└── docs/                        ← vault de Obsidian
    ├── index.md
    ├── como-anadir-una-skill.md
    ├── como-actualizar.md
    ├── gestion-de-datos.md
    ├── gemini-integracion.md
    └── glosario-bancario.md
```

## 6. Tareas

Ejecutar en orden. Al terminar cada fase, hacer un commit con mensaje claro.

### Fase 1: esqueleto del repo
1. Inicializar el repo git y crear la estructura de carpetas de la sección 5.
2. Crear `.gitignore` (incluir `config.yaml`, `__pycache__/`, `.obsidian/workspace*`, ficheros temporales de Excel `~$*`).
3. Crear `README.md` corto con: qué es, cómo instalar, cómo actualizar, cómo contribuir una skill (máx. ~60 líneas).

### Fase 2: skills de ejemplo
4. Crear `skills/_template/SKILL.md` con frontmatter (`name`, `description`) y secciones: *Cuándo usar esta skill*, *Información clave*, *Fuentes de datos*, *Formato de respuesta esperado*, *Límites y avisos*.
5. Crear 3 skills de ejemplo (`credito-hipotecario`, `kyc-aml-basico`, `productos-ahorro`) con contenido **genérico y educativo**, en español. Cada una debe referenciar al menos un fichero de datos mediante una clave de config (por ejemplo `data.tipos_interes`), nunca una ruta fija.
6. Cada skill debe indicar explícitamente que la información es de ejemplo y no constituye asesoramiento financiero.

### Fase 3: datos y configuración
7. Crear `data/sample/tipos_interes.csv` y `data/sample/catalogo_productos.csv` con ~10-20 filas sintéticas cada uno.
8. Crear `config.example.yaml` con, como mínimo:
   ```yaml
   data:
     base_path: "./data/sample"      # cada persona lo cambia a su carpeta de Drive si quiere
     tipos_interes: "tipos_interes.csv"
     catalogo_productos: "catalogo_productos.csv"
   gemini:
     skills_path: ""                 # se rellena según lo verificado en la tarea 10
   ```
9. Escribir `scripts/load_data.py`: lee `config.yaml` (si no existe, usa `config.example.yaml` y avisa), resuelve rutas y carga CSV o Excel según la extensión. Incluir un modo `--check` que verifique que todos los ficheros configurados existen y se pueden leer.

### Fase 3b: ranking de opciones
9b. Escribir `config/criterios.yaml` con criterios de ejemplo (nombre, columna de origen, sentido: mayor/menor es mejor, peso) y filtros de exclusión (p. ej. importe mínimo o plazo máximo).
9c. Escribir `scripts/rank_options.py`: carga el catálogo desde la config, aplica filtros, normaliza, calcula la puntuación ponderada y devuelve el ranking **con el desglose por criterio** de cada opción (que se pueda explicar por qué una opción queda por encima de otra). Salida en tabla legible y en JSON. Tratar valores ausentes de forma explícita (excluir o penalizar, documentado), nunca en silencio.
9d. Escribir `tests/test_rank_options.py` con al menos 3 casos de resultado conocido, incluidos un empate y un valor ausente.
9e. En las skills de ejemplo, indicar que el ranking **se obtiene ejecutando el script** y que el asistente solo lo presenta y lo explica, sin reordenar ni recalcular por su cuenta, y siempre citando los criterios y pesos usados.

### Fase 4: instalación para Gemini
10. **Investigar** en la documentación oficial actual cómo se cargan instrucciones, extensiones o skills personalizadas en las herramientas de Gemini que usa el equipo (por ejemplo, Gemini CLI o Gems). Documentar en `docs/gemini-integracion.md`: qué se confirmó, la fuente y qué queda por validar con el equipo. Si no se puede confirmar un mecanismo de carga, decirlo claramente en vez de suponerlo.
11. Según lo hallado, escribir `install.py` para copiar o enlazar (symlink cuando sea posible, copia en Windows) `skills/*` a la ruta correspondiente. Debe ser idempotente, mostrar qué hace y tener un flag `--dry-run`.
12. Si el mecanismo no admite instalación automática, dejar `install.py` como utilidad que genere un paquete o instrucciones manuales, y explicar el flujo en el README.

### Fase 5: documentación (vault de Obsidian)
13. Escribir los ficheros de `docs/` con enlaces `[[wikilinks]]` entre ellos y un `index.md` como portada.
14. `como-anadir-una-skill.md` debe poder seguirse por alguien no técnico, paso a paso (copiar plantilla, rellenar, probar, abrir PR o avisar).
15. `gestion-de-datos.md` debe explicar la regla: qué va al repo, qué se queda en Drive y por qué, y cómo configurar `config.yaml`.
16. No versionar la configuración personal de Obsidian salvo lo mínimo necesario.

### Fase 6: validación
17. Ejecutar `python scripts/load_data.py --check` y `python install.py --dry-run` y corregir fallos.
18. Verificar que ninguna skill contiene rutas absolutas ni datos que parezcan reales.
19. Revisar que el README permite a alguien nuevo pasar de cero a tener las skills instaladas en menos de 5 minutos.

## 7. Criterios de aceptación

- [ ] Clonar el repo y seguir el README funciona sin pasos ocultos.
- [ ] Las 3 skills de ejemplo siguen la plantilla y no tienen rutas fijas.
- [ ] `load_data.py --check` pasa con la configuración de ejemplo.
- [ ] `install.py --dry-run` describe correctamente qué haría.
- [ ] `docs/` se abre sin errores como vault de Obsidian y se lee bien en GitHub.
- [ ] No hay datos reales, credenciales ni rutas personales en el repo.
- [ ] `rank_options.py` devuelve un ranking reproducible con desglose por criterio y los tests pasan.
- [ ] Cambiar un peso en `config/criterios.yaml` cambia el ranking de forma predecible y queda reflejado en el diff de git.
- [ ] `docs/gemini-integracion.md` distingue claramente lo verificado de lo supuesto.

## 8. Entregable final

Al terminar, el agente debe responder con un resumen breve que incluya:

1. Árbol final del repo.
2. Qué se verificó sobre la carga de skills en Gemini y qué falta por confirmar.
3. Decisiones que tuvo que tomar por su cuenta.
4. Siguientes pasos recomendados para pasar de demo a uso real (migración de las skills reales, permisos del repo, formación al equipo, validación de los criterios de ranking con los banqueros).

## 9. Fuera de alcance en esta fase

- Migrar las skills reales del equipo.
- Automatizaciones de CI/CD, sincronización con Drive o control de acceso avanzado.
- Cualquier otra herramienta de IA distinta de Gemini (solo dejar la estructura preparada).
- RAG, embeddings o bases vectoriales (el corpus es pequeño; documentar en `docs/` en qué punto se reevaluaría).
