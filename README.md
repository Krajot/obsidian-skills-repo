# Skills bancarias (demo)

Demo de cómo un equipo gestiona *skills* de conocimiento bancario con git como
fuente de verdad (en lugar de zips en Drive). Este repo contiene **solo skills**
(+ datos de ejemplo, scripts y evaluación). La documentación general del equipo
(wiki, Obsidian, Drive) vive aparte.

- Una carpeta por skill, autocontenida: `skills/<nombre>/SKILL.md` + `references/`.
- Datos por clave de config, nunca por ruta fija (`config.yaml` local, no versionado).
- Ranking calculado por código determinista (`scripts/rank_options.py`), no por el modelo.
- Datos incluidos: **sintéticos y educativos**; no es asesoramiento financiero.

## Instalación (< 5 minutos)

Requisitos: Python 3.10+ y git.

```bash
git clone https://github.com/Krajot/obsidian-skills-repo.git
cd obsidian-skills-repo
python -m pip install -r requirements.txt
copy config.example.yaml config.yaml    # macOS/Linux: cp config.example.yaml config.yaml
python scripts/load_data.py --check
python scripts/check_skills.py
python install.py --dry-run
python install.py
```

Antes de instalar, lee `notes/gemini-integracion.md` (verificado vs. pendiente).

## Actualizar

```bash
git pull
python scripts/load_data.py --check
python scripts/check_skills.py
python install.py            # idempotente
```

## Evaluación manual

Preguntas de ejemplo en `evals/preguntas.yaml`. Ejecútalas a mano contra Gemini
(con las skills instaladas) y marca PASS/FAIL según `puntos_clave` y si debía
invocar `rank_options.py`. No hay automatización verificada en esta fase; si se
confirma un método sencillo con la API de Gemini, se documentará aquí.

## Contribuir / mantener

Guía paso a paso (no técnica): [CONTRIBUTING.md](CONTRIBUTING.md). Cambios en
criterios, ponderaciones o contenido normativo: los revisa una persona antes de `main`.

## Mapa

| Ruta | Contenido |
|---|---|
| `skills/` | Skills autocontenidas (`SKILL.md` + `references/`) |
| `scripts/` | `load_data.py`, `rank_options.py`, `check_skills.py` |
| `config/criterios.yaml` | Pesos/filtros de ranking (versionado) |
| `data/sample/` | CSV sintéticos |
| `evals/preguntas.yaml` | Preguntas de evaluación manual |
| `tests/` | Tests del ranking |
| `notes/` | Notas técnicas (integración Gemini) |

## Seguridad

Nunca subas `config.yaml`, credenciales ni datos reales (`.gitignore`). Datos
grandes/sensibles van en Drive y se configuran por ruta local.
