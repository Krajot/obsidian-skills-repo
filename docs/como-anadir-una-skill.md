# Cómo añadir una skill

Pensado para alguien que **no usa git a diario**. Solo necesitas un editor de texto
(por ejemplo, VS Code o Bloc de notas) y permiso para crear una carpeta.

## 1. Copiar la plantilla

1. Abre la carpeta `skills/`.
2. Copia la carpeta `_template` y pégala dentro de `skills/`.
3. Renombra la copia con un nombre corto en minúsculas y guiones, por ejemplo
   `mi-nueva-skill`.

> No modifiques `_template`: es el molde para todo el equipo.

## 2. Rellenar el `SKILL.md`

Abre `skills/mi-nueva-skill/SKILL.md`. Verás un encabezado así:

```yaml
---
name: nombre-de-la-skill
description: Describe en una frase qué hace y cuándo usarla.
---
```

- Cambia `name` por el mismo nombre de la carpeta.
- Cambia `description` por una frase clara: es lo que el asistente lee para
  decidir si usa la skill. Incluye palabras que un banquero diría en voz alta.
- Después rellena las secciones: **Cuándo usar**, **Información clave**,
  **Fuentes de datos**, **Formato de respuesta esperado** y **Límites y avisos**.
  Puedes ver ejemplos en [[index|índice de la vault]].

## 3. Usar datos sin escribir rutas

Nunca pegues una ruta como `C:\Users\...\mis-datos.csv`. En su lugar, escribe una
clave de configuración, por ejemplo:

| Lo que pones en la skill | Dónde se define la ruta real |
|---|---|
| `data.tipos_interes` | Tu `config.yaml` local |
| `data.catalogo_productos` | Tu `config.yaml` local |

Copia `config.example.yaml` a `config.yaml` y ajusta `data.base_path` si tus
ficheros están en Drive. Más detalles en [[gestion-de-datos]].

## 4. Si la skill compara opciones

No escribas reglas de ranking en el texto de la skill. Indica que el ranking se
obtiene ejecutando:

```bash
python scripts/rank_options.py --profile ahorro --json
```

Los pesos y filtros están en `config/criterios.yaml` y se versionan en git.
El asistente debe presentar el resultado **sin reordenarlo ni recalcularlo** y
citar criterios, pesos y fecha de los datos.

## 5. Comprobar que funciona

En una terminal, dentro de la carpeta del repo:

```bash
python scripts/load_data.py --check
python -m unittest discover -s tests
python install.py --dry-run
```

- `--check` debe decir “todo correcto” para los ficheros configurados.
- `--dry-run` debe mostrar tu nueva skill en la lista.
- Si algo falla, pide ayuda a una persona técnica con el mensaje exacto.

## 6. Avisar al equipo

- Si tienes acceso a GitHub: crea una rama, haz commit y abre un PR.
- Si no: guarda el fichero y avisa por el canal habitual del equipo con la
  carpeta y un ejemplo de pregunta que debería resolver.

Antes de avisar, revisa esta lista:

- [ ] `SKILL.md` tiene `name` y `description`.
- [ ] El nombre de la carpeta y el `name` coinciden.
- [ ] No hay rutas absolutas ni datos personales o reales.
- [ ] Incluye el aviso de datos sintéticos y no asesoramiento financiero.
- [ ] Las fuentes de datos son claves de config, no rutas fijas.
- [ ] Si hay ranking, dice explícitamente que lo calcula el script.

Para instalarla después, sigue [[como-actualizar]] y la nota de
[[gemini-integracion|integración con Gemini]].
