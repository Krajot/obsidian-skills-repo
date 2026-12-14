# Skills del equipo — demo

Repositorio de ejemplo para gestionar *skills* de conocimiento bancario con git como
fuente de verdad, en lugar de compartir zips por Drive.

- Una carpeta por skill en `skills/<nombre>/SKILL.md`.
- Los datos no viven dentro de las skills: se referencian por clave desde `config.yaml`.
- La documentación (`docs/`) se lee en GitHub y se abre como vault de Obsidian.
- Todos los datos incluidos son **sintéticos y educativos**; no son asesoramiento financiero.

## Instalación (menos de 5 minutos)

Requisitos: Python 3.10+ y git. Las dependencias opcionales permiten leer Excel:

```bash
python -m pip install -r requirements.txt
```

1. Clona el repo y entra en él:

   ```bash
   git clone https://github.com/Krajot/obsidian-skills-repo.git
   cd obsidian-skills-repo
   ```

2. Crea tu configuración local (no se versiona):

   ```bash
   cp config.example.yaml config.yaml    # Windows: copy config.example.yaml config.yaml
   ```

   Si tus datos están en Drive, cambia `data.base_path` en `config.yaml`.

3. Comprueba que los datos se leen y que el instalador haría lo esperado:

   ```bash
   python scripts/load_data.py --check
   python install.py --dry-run
   ```

4. Instala o actualiza las skills:

   ```bash
   python install.py
   ```

Todo lo relativo a la ruta de instalación de Gemini está en
[docs/gemini-integracion.md](docs/gemini-integracion.md).

## Actualizar

```bash
git pull
python install.py          # idempotente: vuelve a copiar/enlazar las skills
```

## Contribuir una skill

1. Copia `skills/_template/` a `skills/mi-nueva-skill/`.
2. Rellena `SKILL.md` y referencia los datos por clave de config, nunca por ruta fija.
3. Ejecuta `python scripts/load_data.py --check` y `python -m unittest discover -s tests`.
4. Abre un PR (o avisa al responsable si no usas git).

Guía paso a paso, pensada para perfiles no técnicos:
[docs/como-anadir-una-skill.md](docs/como-anadir-una-skill.md).

## Mapa del repo

| Ruta | Contenido |
|---|---|
| `skills/` | Una carpeta por skill (`SKILL.md`) |
| `scripts/` | `load_data.py` (datos) y `rank_options.py` (ranking determinista) |
| `config/criterios.yaml` | Pesos y filtros del ranking (versionados) |
| `tests/` | Casos de prueba del ranking |
| `data/sample/` | CSV sintéticos de ejemplo |
| `docs/` | Vault de Obsidian con la documentación |

## Seguridad

- Nunca subas `config.yaml`, credenciales ni datos sensibles: está en `.gitignore`.
- Los datos grandes, Excel o confidenciales se quedan en Drive y se configuran por ruta local.
- Para el modelo, el ranking lo calcula `scripts/rank_options.py`, no el asistente.
