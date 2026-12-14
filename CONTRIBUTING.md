# Cómo añadir o actualizar una skill

Guía paso a paso para personas no técnicas. Solo necesitas un editor de texto.

## 1. Copiar la plantilla

1. Abre la carpeta `skills/`.
2. Copia `_template/` y renómbrala con un nombre corto en minúsculas y guiones
   (ej. `mi-nueva-skill`). No modifiques `_template`.

## 2. Rellenar `SKILL.md`

Completa el frontmatter (la parte entre `---`):

```yaml
name: mi-nueva-skill            # igual que la carpeta
description: Qué hace y cuándo usarla (1-2 frases, con palabras que diría un banquero)
responsable: Nombre o equipo
ultima_revision: 2026-12-14
revisar_antes_de: 2027-06-14     # fecha en la que hay que revisarla
fuentes: []                      # o lista de fuentes con fecha de consulta
datos: [catalogo_productos]      # claves de config.yaml que usa (o [])
```

Rellena las secciones: **Cuándo usar esta skill**, **Pasos / criterios**,
**Fuentes de datos**, **Formato de respuesta esperado**, **Límites y avisos**.
El `SKILL.md` debe ser corto; el detalle va en `references/`.

## 3. Añadir referencias (detalle)

En `references/` guarda la información que la skill necesita para decidir:

- Definiciones, criterios y ejemplos.
- Si usa datos, crea `references/datos-<nombre>.md` con una tabla de columnas
  (nombre, significado, unidad, notas) y desde cuándo son válidos los datos.

**Regla clave**: la skill debe ser autocontenida. Si enlazas un documento externo,
ponlo en una sección "Más información" con la **fecha de consulta** y deja claro
que es un complemento: la skill debe funcionar sin él.

## 4. Datos: nunca rutas fijas

En la skill escribe la clave (`data.catalogo_productos`), no una ruta como
`C:\...\archivo.xlsx`. La ruta real va en tu `config.yaml` local (copia de
`config.example.yaml`). `config.yaml` no se sube al repo.

## 5. Comprobar antes de compartir

En una terminal, dentro del repo:

```bash
python scripts/load_data.py --check
python scripts/check_skills.py
python -m unittest discover -s tests
python install.py --dry-run
```

- `check_skills.py` avisa de campos faltantes, fechas vencidas, referencias rotas
  o columnas que no coinciden con los datos.
- Si algo falla, copia el mensaje y pide ayuda al responsable técnico.

## 6. Probar con preguntas de evaluación

Abre `evals/preguntas.yaml` y prueba las preguntas relacionadas con tu skill
contra Gemini (o la herramienta del equipo). Anota si la respuesta incluyó los
puntos clave y si, cuando correspondía, usó `rank_options.py` sin reordenar.

## 7. Pedir revisión y publicar

- Con git: crea una rama, haz commit y abre un **Pull Request**.
- Sin git: envía la carpeta al responsable.

**Regla obligatoria**: los cambios en **criterios, ponderaciones o contenido
normativo** los revisa una persona antes de pasar a `main`. Ningún agente
reescribe skills por su cuenta: como mucho propone cambios mediante un PR.

## Checklist

- [ ] `name` y nombre de carpeta coinciden.
- [ ] Frontmatter completo (`responsable`, `ultima_revision`, `revisar_antes_de`, `fuentes`, `datos`).
- [ ] Sin rutas absolutas ni datos reales/personales.
- [ ] Aviso de datos sintéticos y no asesoramiento financiero.
- [ ] Si usa datos: `references/datos-*.md` con columnas y vigencia.
- [ ] Si enlaza algo externo: fecha de consulta y funciona sin el enlace.
- [ ] `python scripts/check_skills.py` pasa (o solo avisos entendidos).
- [ ] `python -m unittest discover -s tests` pasa.
