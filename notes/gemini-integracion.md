# Integración con Gemini

> Consulta realizada el **2026-12-14** en documentación oficial. Separa lo
> **verificado** de lo que queda **por validar con el equipo**.

## ✅ Verificado en documentación oficial

### Gemini CLI (Agent Skills)

Fuente: <https://geminicli.com/docs/cli/skills/> (última actualización de la página: 2026-04-30).

- Gemini CLI admite **Agent Skills**, basadas en el estándar abierto
  [agentskills.io](https://agentskills.io). Una skill es un **directorio con
  `SKILL.md`** más recursos opcionales. Encaja con el formato de este repo.
- Al iniciar una sesión, la CLI descubre skills y carga en el prompt solo
  **nombre y descripción**; el cuerpo se inyecta cuando el modelo activa la skill
  mediante `activate_skill`, previa confirmación del usuario.
- **Rutas de descubrimiento** (de menor a mayor prioridad):
  1. skills integradas;
  2. skills de extensiones instaladas;
  3. `~/.gemini/skills/` o alias `~/.agents/skills/` (**usuario**);
  4. `.gemini/skills/` o alias `.agents/skills/` (**workspace**, pensado para
     compartir por control de versiones).
- Si hay skills con el mismo nombre, gana la de mayor prioridad; dentro del mismo
  nivel, `.agents/skills/` tiene prioridad sobre `.gemini/skills/`.
- Gestión desde la CLI: `/skills list`, `/skills link <ruta>`, `/skills enable`,
  `/skills disable`, `/skills reload`, y `gemini skills install <URL> --path
  skills/<nombre> --scope workspace --consent`.
- Las **extensiones** pueden incluir prompts, comandos, MCP, hooks y agent skills,
  e instalarse con `gemini extensions install <URL>`. Fuente:
  <https://geminicli.com/docs/extensions/>.

Fuentes adicionales consultadas:

- Comandos personalizados (`~/.gemini/commands/` y `<proyecto>/.gemini/commands/`):
  <https://geminicli.com/docs/cli/custom-commands/>.
- Contexto de proyecto (`GEMINI.md`): documentado en el índice de la CLI,
  <https://geminicli.com/docs/>.

### Gems de la app web de Gemini

Fuente: <https://support.google.com/gemini/answer/15235603?hl=en>.

- Se crean en `gemini.google.com` → Settings → Gems → New Gem.
- Se les puede dar **instrucciones** y añadir archivos en “Knowledge” (subidos
  desde el equipo o desde Drive).
- **No aparece en esa documentación** un mecanismo para instalar automáticamente
  carpetas `SKILL.md` ni una ruta de skills local en Gems. Por tanto, la
  integración con Gems en esta demo es **manual** (ver más abajo).

###⚠️ Aviso importante detectado en la propia documentación

La web de Gemini CLI muestra este aviso: *“Unpaid tier and Google One users:
Gemini CLI was replaced by Antigravity CLI on June 18th, 2026”* y también indica
que Gemini CLI no está optimizado para Gemini 4 Neon, para lo que recomienda
Antigravity CLI. Esto es un hecho verificado en la fuente, pero **no sabemos si
afecta a las licencias del equipo**.

## ❓ Sin confirmar / a validar con el equipo

1. **Qué herramienta usa realmente el equipo**: ¿Gemini CLI, Antigravity CLI,
   Gems en la web u otra? La respuesta cambia el mecanismo de carga.
2. Si usan Gemini CLI: versión instalada y si tiene Agent Skills habilitadas
   (comprobar con `gemini skills list --all`).
3. **¿Llegan `references/` y los scripts al asistente?** En Gemini CLI, al activar
   una skill se inyecta el cuerpo de `SKILL.md` y se concede acceso al directorio
   de la skill (por tanto `references/` debería ser legible); los scripts del repo
   (`scripts/*.py`) solo llegan si el workspace/repo está accesible en la sesión.
   Esto hay que validarlo en el entorno real del equipo (CLI vs Gems web).
4. Si usan Gems: no hay evidencia oficial de carga automática de skills; habría
   que pegar instrucciones y subir archivos a Knowledge a mano (y no hay ejecución
   local de scripts garantizada en esa superficie).
5. Permisos del directorio de usuario (`~/.gemini/skills`) en los equipos
   corporativos y compatibilidad con directorios/`symlink` en Windows.
6. Si Antigravity CLI sustituye a Gemini CLI en sus licencias, hay que verificar
   su mecanismo de skills antes de dar por buena la instalación automática.
7. Nivel de consentimiento: la CLI pide confirmación al activar una skill; hay
   que validar si ese flujo es aceptable en el equipo.

**No suponer** que Gems lee `~/.gemini/skills` ni que la app web carga carpetas
locales: no está documentado en las fuentes consultadas.

## Cómo instala esta demo

`install.py` sigue las rutas documentadas para Gemini CLI:

- `--scope workspace` (por defecto): `<raíz del repo>/.gemini/skills/`.
- `--scope user`: `~/.gemini/skills/`.
- `gemini.skills_path` en `config.yaml` sobrescribe la ruta de destino.
- Se omite `skills/_template` salvo `--include-template`.
- Se usa `symlink` cuando es posible; en Windows se cae a copia si falla.
- `--dry-run` solo describe acciones; la ejecución normal es idempotente.
- `--package DIR` genera una carpeta con las skills y un `INSTRUCCIONES.md`
  para el flujo manual de Gems.

Tras instalar, en Gemini CLI: `/skills list` y, si hiciera falta, `/skills reload`.
En Gems: abrir el Gem, pegar las instrucciones de `SKILL.md` en el campo de
instrucciones y subir los archivos de la skill a Knowledge; repetir tras cada
actualización (no hay sincronización automática verificada).

## Actualizar esta nota

Si el equipo confirma otra herramienta o mecanismo: actualizar este fichero con
la fecha, la fuente oficial y el cambio; después ajustar `install.py`.
