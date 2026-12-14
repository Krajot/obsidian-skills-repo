# Cómo actualizar

## Actualización normal (cada vez que el repo cambie)

1. Traer los cambios:

   ```bash
   git pull
   ```

2. Comprobar los datos y ver qué hará el instalador:

   ```bash
   python scripts/load_data.py --check
   python install.py --dry-run
   ```

3. Instalar o actualizar las skills en la ruta de Gemini:

   ```bash
   python install.py
   ```

   `install.py` es idempotente: si la skill ya está y no cambió, lo dice y no
   hace nada. Usa `python install.py --scope user` para instalar en
   `~/.gemini/skills` en lugar de la carpeta del repo.

4. En Gemini CLI, si no aparece la skill nueva: `/skills list` y `/skills reload`.

5. Si usas **Gems en la web**, la instalación es manual: volver a pegar el
   `SKILL.md` y subir los archivos a Knowledge. Ver
   [[gemini-integracion|integración con Gemini]] antes de dar nada por supuesto.

## Cambiar tus datos (sin tocar el repo copiado)

Edita tu `config.yaml` local: `data.base_path` puede apuntar a tu carpeta de
Drive con Excel o CSV. Después ejecuta `python scripts/load_data.py --check`.
`config.yaml` está en `.gitignore`: **nunca** se sube al repo. Reglas completas
en [[gestion-de-datos]].

## Cambiar criterios de ranking

1. Edita `config/criterios.yaml`: pesos, dirección (`max`/`min`) y filtros.
2. Comprueba el efecto antes y después con el mismo dataset:

   ```bash
   python scripts/rank_options.py --profile ahorro
   ```

3. Añade o ajusta un caso en `tests/test_rank_options.py` si el cambio altera
   el comportamiento esperado.
4. Ejecuta `python -m unittest discover -s tests` y commitea el diff: así
   cualquier cambio de pesos queda explicado en el historial de git.

## Volver atrás

Si una actualización rompe algo:

```bash
git log --oneline -5          # localiza el commit anterior
git checkout <commit> -- .    # o pide ayuda al responsable del repo
git pull
python install.py
```

## Mantener la documentación

Cambiar `README.md` no es obligatorio para las skills, pero si cambias la
forma de instalar o de configurar datos, actualiza [[index|el índice]],
[[gestion-de-datos]] y [[gemini-integracion]] en el mismo commit.
