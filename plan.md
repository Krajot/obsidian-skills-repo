# Plan: demo de repositorio de skills bancarias (git como fuente de verdad)

## 1. Objetivo

Construir una **demo funcional** de cómo un equipo puede gestionar sus *skills* de conocimiento bancario con git como fuente de verdad, en lugar de compartir zips en Drive.

El foco son las **skills**. La documentación general del equipo (wikis, Obsidian, Drive, etc.) vive aparte y queda fuera de este repo y de este proceso.

La demo debe demostrar que:

1. Las skills viven versionadas en un único repo, una carpeta por skill, y cada skill es **autocontenida** (lleva consigo lo que necesita para decidir bien).
2. Los datos (Excel/CSV) se mantienen fuera de las skills y se referencian mediante configuración.
3. Los rankings de opciones los calcula **código determinista y explicable**, no el modelo.
4. Se puede detectar de forma sencilla qué skills están **caducadas o inconsistentes** con sus datos.
5. Un miembro del equipo puede instalar o actualizar las skills con un solo comando.

## 2. Contexto

- El equipo usa actualmente **Gemini**.
- Las skills hoy se distribuyen como **zips en un Drive compartido**.
- Las skills contienen principalmente **información y criterios sobre temas bancarios** para ayudar a banqueros a tomar decisiones, por ejemplo ranqueando opciones. Se alimentan de ficheros Excel y CSV que están en el mismo Drive.
- El volumen de skills y datos es **pequeño**.
- Parte del equipo puede no ser técnica: la solución debe ser **simple**. Nada de infraestructura pesada.

## 3. Decisiones de diseño (ya tomadas, no reabrir)

| Tema | Decisión |
|---|---|
| Alcance del repo | Solo skills (más sus datos de ejemplo, scripts y evaluación). Sin vault de Obsidian ni wiki de documentación general |
| Fuente de verdad | Un repo git, rama `main`; PRs solo para cambios importantes |
| Formato de skill | Carpeta con `SKILL.md` corto (frontmatter + instrucciones) y carpeta `references/` con el detalle (definiciones, criterios, descripción de columnas de los datos) |
| Skills autocontenidas | Lo esencial para decidir va dentro de la skill. Los enlaces a documentos externos son solo complemento ("ver más"), con la fecha en que se consultaron, nunca una dependencia |
| Datos pequeños y no sensibles | CSV dentro del repo, en `data/sample/` |
| Datos grandes, Excel o sensibles | Fuera del repo (Drive); ruta definida en `config.yaml` local |
| Credenciales y rutas personales | Nunca en el repo; `config.yaml` en `.gitignore`, `config.example.yaml` versionado |
| RAG / índice vectorial | **No en esta fase.** Corpus pequeño: las skills se cargan completas. Reevaluar solo si crece el volumen o baja la precisión |
| Rankings y cálculos | Los hace **código determinista** (`scripts/rank_options.py`), no el modelo. La skill indica cuándo invocarlo e interpreta el resultado |
| Criterios de ranking | Pesos y reglas en `config/criterios.yaml`, versionado, para que cada cambio deje historial |
| Caducidad de contenido | Metadatos en el frontmatter y un script que lista lo caducado. Ningún agente reescribe skills por su cuenta |
| Herramientas extra | Sin Git LFS, DVC, WikiSkill ni CI complejo en esta fase |

## 4. Restricciones

- **Usar solo datos sintéticos.** No presentarlos como datos reales de ningún banco y no pedir ni incluir información confidencial.
- Mantener todo **pequeño y legible**: pocos ficheros, scripts cortos y comentados.
- Los scripts deben funcionar en macOS, Linux y Windows (Python 3 estándar; dependencias mínimas: `pyyaml` y `pandas`/`openpyxl` si son necesarias).
- No asumir cómo carga Gemini las skills: **verificarlo en la documentación oficial** (ver tarea 11) antes de escribir el instalador, y dejar anotado lo que se confirmó y lo que no.
- No crear documentación general del equipo: solo `README.md` y `CONTRIBUTING.md`.

## 5. Estructura objetivo del repo

```text
skills-repo/
├── README.md
├── CONTRIBUTING.md              ← cómo añadir y actualizar una skill (para no técnicos)
├── plan.md                      ← este fichero
├── .gitignore                   ← incluye config.yaml
├── config.example.yaml
├── install.py                   ← instala/actualiza las skills en la ruta que use Gemini
├── skills/
│   ├── _template/
│   │   ├── SKILL.md             ← plantilla de skill
│   │   └── references/
│   │       └── ejemplo.md
│   ├── credito-hipotecario/
│   │   ├── SKILL.md
│   │   └── references/
│   ├── kyc-aml-basico/
│   │   ├── SKILL.md
│   │   └── references/
│   └── productos-ahorro/
│       ├── SKILL.md
│       └── references/
│           └── datos-catalogo-productos.md   ← descripción de columnas del CSV que usa
├── scripts/
│   ├── load_data.py             ← lee la ruta de datos desde config y carga CSV/Excel
│   ├── rank_options.py          ← ranking determinista y explicable según criterios
│   └── check_skills.py          ← caducidad, enlaces rotos y coherencia con los datos
├── config/
│   └── criterios.yaml           ← pesos, filtros y reglas de ranking (versionado)
├── data/
│   └── sample/
│       ├── tipos_interes.csv
│       └── catalogo_productos.csv
├── evals/
│   └── preguntas.yaml           ← preguntas de ejemplo con respuesta y skill esperadas
├── tests/
│   └── test_rank_options.py     ← casos con resultado esperado
└── notes/
    └── gemini-integracion.md    ← qué se verificó sobre la carga de skills en Gemini
```

## 6. Tareas

Ejecutar en orden. Al terminar cada fase, hacer un commit con mensaje claro.

### Fase 1: esqueleto del repo
1. Inicializar el repo git y crear la estructura de carpetas de la sección 5.
2. Crear `.gitignore` (incluir `config.yaml`, `__pycache__/`, ficheros temporales de Excel `~$*`).
3. Crear `README.md` corto con: qué es, cómo instalar, cómo actualizar (máx. ~60 líneas). Dejar claro que la documentación general del equipo no vive aquí.

### Fase 2: skills de ejemplo
4. Crear `skills/_template/SKILL.md` con este frontmatter y secciones:
   ```yaml
   ---
   name: nombre-de-la-skill
   description: Una o dos frases: qué hace y cuándo usarla
   responsable: nombre o equipo
   ultima_revision: AAAA-MM-DD
   revisar_antes_de: AAAA-MM-DD
   fuentes: []        # lista de fuentes con fecha de consulta
   datos: []          # claves de config.yaml de los ficheros de datos que usa
   ---
   ```
   Secciones: *Cuándo usar esta skill*, *Pasos / criterios*, *Fuentes de datos*, *Formato de respuesta esperado*, *Límites y avisos*. El `SKILL.md` debe ser corto; el detalle va en `references/`.
5. Crear 3 skills de ejemplo (`credito-hipotecario`, `kyc-aml-basico`, `productos-ahorro`) con contenido genérico y educativo, en español. Cada una:
   - Es autocontenida: lo esencial está en el `SKILL.md` y su `references/`.
   - Referencia sus datos mediante claves de config (por ejemplo `data.tipos_interes`), nunca rutas fijas.
   - Indica que la información es de ejemplo y no constituye asesoramiento financiero.
6. En las skills que usen datos, añadir en `references/` una nota `datos-<fichero>.md` con una tabla de columnas (nombre, significado, unidad, notas) y desde cuándo son válidos los datos.
7. Si una skill enlaza a un documento externo, el enlace va en una sección "Más información" con la fecha de consulta, y la skill debe funcionar sin él.

### Fase 3: datos y configuración
8. Crear `data/sample/tipos_interes.csv` y `data/sample/catalogo_productos.csv` con ~10-20 filas sintéticas cada uno.
9. Crear `config.example.yaml` con, como mínimo:
   ```yaml
   data:
     base_path: "./data/sample"      # cada persona lo cambia a su carpeta de Drive si quiere
     tipos_interes: "tipos_interes.csv"
     catalogo_productos: "catalogo_productos.csv"
   gemini:
     skills_path: ""                 # se rellena según lo verificado en la tarea 11
   ```
10. Escribir `scripts/load_data.py`: lee `config.yaml` (si no existe, usa `config.example.yaml` y avisa), resuelve rutas y carga CSV o Excel según la extensión. Incluir un modo `--check` que verifique que todos los ficheros configurados existen y se pueden leer.

### Fase 3b: ranking de opciones
10b. Escribir `config/criterios.yaml` con criterios de ejemplo (nombre, columna de origen, sentido: mayor/menor es mejor, peso) y filtros de exclusión (p. ej. importe mínimo o plazo máximo).
10c. Escribir `scripts/rank_options.py`: carga el catálogo desde la config, aplica filtros, normaliza, calcula la puntuación ponderada y devuelve el ranking **con el desglose por criterio** de cada opción (que se pueda explicar por qué una opción queda por encima de otra). Salida en tabla legible y en JSON. Tratar valores ausentes de forma explícita (excluir o penalizar, documentado), nunca en silencio.
10d. Escribir `tests/test_rank_options.py` con al menos 3 casos de resultado conocido, incluidos un empate y un valor ausente.
10e. En las skills de ejemplo, indicar que el ranking **se obtiene ejecutando el script** y que el asistente solo lo presenta y lo explica, sin reordenar ni recalcular por su cuenta, y siempre citando los criterios y pesos usados.

### Fase 4: instalación para Gemini
11. **Investigar** en la documentación oficial actual cómo se cargan instrucciones, extensiones o skills personalizadas en las herramientas de Gemini que usa el equipo (por ejemplo, Gemini CLI o Gems). Documentar en `notes/gemini-integracion.md`: qué se confirmó, la fuente y qué queda por validar con el equipo. Si no se puede confirmar un mecanismo de carga, decirlo claramente en vez de suponerlo. Comprobar también si las subcarpetas `references/` y los scripts llegan al asistente.
12. Según lo hallado, escribir `install.py` para copiar o enlazar (symlink cuando sea posible, copia en Windows) `skills/*` a la ruta correspondiente. Debe ser idempotente, mostrar qué hace y tener un flag `--dry-run`. Excluir `_template`.
13. Si el mecanismo no admite instalación automática, dejar `install.py` como utilidad que genere un paquete o instrucciones manuales, y explicar el flujo en el README.

### Fase 5: mantenimiento y evaluación
14. Escribir `scripts/check_skills.py` con estas comprobaciones, y salida clara (OK / aviso / error) y código de salida distinto de cero si hay errores:
    - El frontmatter tiene todos los campos obligatorios.
    - `revisar_antes_de` no ha vencido (error) o vence en menos de 30 días (aviso).
    - Los ficheros de `references/` enlazados desde el `SKILL.md` existen.
    - Para cada clave en `datos`, existe el fichero configurado y las cabeceras reales coinciden con las columnas descritas en `references/datos-*.md` (aviso si no).
15. Crear `evals/preguntas.yaml` con ~10 preguntas de ejemplo (formato: pregunta, skill esperada, puntos clave de la respuesta correcta, y si debe invocar `rank_options.py`). Documentar en el README cómo ejecutarlas a mano contra Gemini y anotar resultados. Si hay un método sencillo y verificado de automatizarlo con la API de Gemini, proponerlo, pero no asumirlo.
16. Escribir `CONTRIBUTING.md`: paso a paso, pensado para alguien no técnico (copiar la plantilla, rellenar el frontmatter, añadir `references/`, ejecutar `check_skills.py`, probar con las preguntas de evaluación, abrir PR o avisar al responsable). Incluir la regla de que los cambios en criterios, ponderaciones o contenido normativo siempre los revisa una persona antes de pasar a `main`.

### Fase 6: validación
17. Ejecutar `python scripts/load_data.py --check`, `python scripts/check_skills.py`, `python install.py --dry-run` y los tests, y corregir fallos.
18. Verificar que ninguna skill contiene rutas absolutas ni datos que parezcan reales.
19. Revisar que el README permite a alguien nuevo pasar de cero a tener las skills instaladas en menos de 5 minutos.

## 7. Criterios de aceptación

- [ ] Clonar el repo y seguir el README funciona sin pasos ocultos.
- [ ] Cada skill de ejemplo sigue la plantilla, es autocontenida y no tiene rutas fijas.
- [ ] Ninguna skill depende de un documento externo para funcionar.
- [ ] `load_data.py --check` pasa con la configuración de ejemplo.
- [ ] `rank_options.py` devuelve un ranking reproducible con desglose por criterio y los tests pasan.
- [ ] Cambiar un peso en `config/criterios.yaml` cambia el ranking de forma predecible y queda reflejado en el diff de git.
- [ ] `check_skills.py` detecta correctamente, en pruebas provocadas, una skill caducada, un enlace roto a `references/` y una cabecera de CSV que no coincide.
- [ ] `install.py --dry-run` describe correctamente qué haría.
- [ ] `notes/gemini-integracion.md` distingue claramente lo verificado de lo supuesto.
- [ ] No hay datos reales, credenciales ni rutas personales en el repo.

## 8. Entregable final

Al terminar, el agente debe responder con un resumen breve que incluya:

1. Árbol final del repo.
2. Qué se verificó sobre la carga de skills en Gemini y qué falta por confirmar.
3. Decisiones que tuvo que tomar por su cuenta.
4. Siguientes pasos recomendados para pasar de demo a uso real (migración de las skills reales, permisos del repo, formación al equipo, validación de los criterios de ranking con los banqueros, definición de responsables y fechas de revisión).

## 9. Fuera de alcance en esta fase

- Documentación general del equipo (wiki, Obsidian, Drive): vive aparte y no entra en este proceso.
- Migrar las skills reales del equipo.
- RAG, embeddings o bases vectoriales (el corpus es pequeño).
- WikiSkill o cualquier bucle en que un agente reescriba skills automáticamente. Si en el futuro se propone que un agente sugiera actualizaciones, será mediante pull requests aprobados por una persona.
- Automatizaciones de CI/CD, sincronización con Drive o control de acceso avanzado.
- Cualquier otra herramienta de IA distinta de Gemini (solo dejar la estructura preparada).
