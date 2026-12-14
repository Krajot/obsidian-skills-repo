# Skills del equipo — demo

Repo de ejemplo para gestionar *skills* de conocimiento bancario con git como fuente
de verdad, en lugar de compartir zips por Drive.

- Una carpeta por skill: `skills/<nombre>/SKILL.md`.
- Los datos se referencian por clave de config, nunca por ruta fija.
- `docs/` se lee en GitHub y se abre como vault de Obsidian: [índice](docs/index.md).
- Datos **sintéticos y educativos**; no es asesoramiento financiero.

## Instalación (menos de 5 minutos)

Requisitos: Python 3.10+ y git.

```bash
git clone https://github.com/Krajot/obsidian-skills-repo.git
cd obsidian-skills-repo
python -m pip install -r requirements.txt
copy config.example.yaml config.yaml    # macOS/Linux: cp config.example.yaml config.yaml
python scripts/load_data.py --check     # verifica los ficheros configurados
python install.py --dry-run             # describe los cambios
python install.py                       # instala o actualiza las skills
```

Si tus datos están en Drive, cambia `data.base_path` en `config.yaml`
([gestión de datos](docs/gestion-de-datos.md)). Antes de instalar, lee
[integración con Gemini](docs/gemini-integracion.md): distingue lo verificado
de lo pendiente de confirmar con el equipo.

## Actualizar

```bash
git pull
python scripts/load_data.py --check
python install.py            # idempotente
```

En Gemini CLI usa `/skills list` o `/skills reload` si no aparece una skill.

## Contribuir una skill

1. Copia `skills/_template/` a `skills/mi-nueva-skill/`.
2. Rellena `SKILL.md`; referencia datos por clave y añade el aviso de datos sintéticos.
3. Ejecuta `python scripts/load_data.py --check` y `python -m unittest discover -s tests`.
4. Abre un PR o avisa al responsable. Guía sin git: [cómo añadir una skill](docs/como-anadir-una-skill.md).

## Mapa del repo

| Ruta | Contenido |
|---|---|
| `skills/` | Una carpeta por skill (`SKILL.md`) |
| `scripts/` | `load_data.py` y `rank_options.py` (ranking determinista) |
| `config/criterios.yaml` | Pesos y filtros del ranking (versionados) |
| `tests/` | Casos de resultado conocido |
| `data/sample/` | CSV sintéticos |
| `docs/` | Vault de Obsidian |

## Seguridad

Nunca subas `config.yaml`, credenciales ni datos reales: `config.yaml` está en
`.gitignore`. Los datos grandes, Excel o sensibles se quedan en Drive y se
configuran por ruta local. El ranking lo calcula el script, no el modelo.
