#!/usr/bin/env python3
"""Comprueba caducidad, referencias y coherencia de datos en las skills.

Uso:
    python scripts/check_skills.py
    python scripts/check_skills.py --config config.yaml

Salida: OK / AVISO / ERROR. Código de salida != 0 si hay errores.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from load_data import REPO_ROOT, load_config, read_table, resolve_data_path  # noqa: E402

REQUIRED_FIELDS = [
    "name",
    "description",
    "responsable",
    "ultima_revision",
    "revisar_antes_de",
    "fuentes",
    "datos",
]
DATE_FMT = "%Y-%m-%d"


def _safe_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def parse_frontmatter(text: str) -> dict | None:
    """Parser mínimo YAML-like para el frontmatter (sin depender de PyYAML aquí)."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    block = text[4:end]
    # Intentar PyYAML primero para listas/dicts reales.
    try:
        import yaml

        data = yaml.safe_load(block) or {}
        return data if isinstance(data, dict) else None
    except Exception:
        pass
    # Fallback muy simple: claves "campo: valor".
    data: dict[str, str] = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data


def parse_date(value: object, field: str, skill: str, errors: list[str]) -> date | None:
    if value is None or str(value).strip() in {"", "[]"}:
        errors.append(f"[{skill}] falta campo obligatorio: {field}")
        return None
    text = str(value).strip().strip('"').strip("'")
    try:
        return datetime.strptime(text, DATE_FMT).date()
    except ValueError:
        errors.append(f"[{skill}] {field} no tiene formato AAAA-MM-DD: {value!r}")
        return None


def extract_md_links(text: str) -> list[str]:
    return re.findall(r"\]\(([^)]+)\)", text)


def extract_data_columns(reference_path: Path) -> list[str]:
    """Lee la primera columna de tablas markdown (nombre de columna)."""
    if not reference_path.is_file():
        return []
    columns = []
    for line in reference_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip().strip("`") for cell in line.strip("|").split("|")]
        if not cells or cells[0].lower() in {"columna", "column", "---", ""}:
            continue
        if set(cells[0]) <= {"-", ":"}:
            continue
        columns.append(cells[0])
    return columns


def check_skill(skill_dir: Path, config: dict, today: date) -> tuple[list[str], list[str], list[str]]:
    oks: list[str] = []
    warnings: list[str] = []
    errors: list[str] = []
    name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return oks, warnings, [f"[{name}] falta SKILL.md"]

    text = skill_md.read_text(encoding="utf-8", errors="replace")
    meta = parse_frontmatter(text)
    if meta is None:
        errors.append(f"[{name}] frontmatter YAML inválido o ausente")
        return oks, warnings, errors

    # Campos obligatorios
    for field in REQUIRED_FIELDS:
        value = meta.get(field)
        missing = value is None or (isinstance(value, str) and not value.strip()) or (
            isinstance(value, list) and field not in {"fuentes", "datos"} and len(value) == 0
        )
        # fuentes/datos pueden ser listas vacías pero el campo debe existir
        if field in {"fuentes", "datos"}:
            if field not in meta:
                errors.append(f"[{name}] falta campo obligatorio: {field}")
        elif missing:
            errors.append(f"[{name}] falta campo obligatorio: {field}")
    if str(meta.get("name", "")).strip() != name:
        warnings.append(f"[{name}] frontmatter name='{meta.get('name')}' no coincide con la carpeta")
    oks.append(f"[{name}] frontmatter leído")

    # Caducidad
    revisar = parse_date(meta.get("revisar_antes_de"), "revisar_antes_de", name, errors)
    parse_date(meta.get("ultima_revision"), "ultima_revision", name, errors)
    if revisar:
        if revisar < today:
            errors.append(f"[{name}] CADUCADA: revisar_antes_de={revisar} (hoy {today})")
        elif revisar <= today + timedelta(days=30):
            warnings.append(f"[{name}] vence pronto: revisar_antes_de={revisar} (<= 30 días)")
        else:
            oks.append(f"[{name}] vigencia OK hasta {revisar}")

    # Referencias enlazadas desde SKILL.md
    for link in extract_md_links(text):
        if link.startswith(("http://", "https://", "mailto:", "#")):
            continue
        # Ignorar anclas
        link_path = link.split("#", 1)[0]
        if not link_path:
            continue
        target = (skill_dir / link_path).resolve()
        # permitir enlaces a rutas del repo (../../config/...) pero avisar si no existe
        if not target.exists():
            # probar relativo al repo
            repo_target = (REPO_ROOT / link_path).resolve()
            if not repo_target.exists():
                errors.append(f"[{name}] enlace roto: {link}")

    # Coherencia de datos
    datos = meta.get("datos") or []
    if isinstance(datos, str):
        datos = [d.strip() for d in datos.strip("[]").split(",") if d.strip()]
    for key in datos:
        # Fichero configurado existe
        try:
            data_path = resolve_data_path(config, str(key))
            rows = read_table(data_path)
            actual_headers = list(rows[0].keys()) if rows else []
            oks.append(f"[{name}] dato '{key}' legible ({data_path.name}, {len(actual_headers)} columnas)")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"[{name}] dato '{key}' no disponible: {exc}")
            actual_headers = []

        # Referencia de columnas
        ref_doc = None
        for candidate in [
            skill_dir / "references" / f"datos-{key}.md",
            skill_dir / "references" / f"datos-{str(key).replace('_', '-')}.md",
        ]:
            if candidate.is_file():
                ref_doc = candidate
                break
        if ref_doc is None:
            warnings.append(f"[{name}] falta references/datos-{key}.md para la clave '{key}'")
            continue
        documented = extract_data_columns(ref_doc)
        if not documented:
            warnings.append(f"[{name}] {ref_doc.name} no tiene tabla de columnas legible")
            continue
        # Comparar cabeceras documentadas vs reales
        doc_set = {c.strip() for c in documented}
        real_set = {c.strip() for c in actual_headers}
        # ignorar celdas que claramente no son nombres de columna
        doc_set = {c for c in doc_set if c and not c.lower().startswith("vigencia") and " " not in c and c != "---"}
        missing_in_data = doc_set - real_set
        missing_in_doc = real_set - doc_set
        if missing_in_data:
            warnings.append(f"[{name}] columnas documentadas pero ausentes en datos ({key}): {sorted(missing_in_data)}")
        if missing_in_doc:
            warnings.append(f"[{name}] columnas en datos no documentadas ({key}): {sorted(missing_in_doc)}")
        if not missing_in_data and not missing_in_doc and real_set:
            oks.append(f"[{name}] cabeceras de '{key}' coinciden con la referencia")

    return oks, warnings, errors


def main() -> int:
    _safe_stdout()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", help="Ruta a config.yaml")
    parser.add_argument("--skills-dir", default=str(REPO_ROOT / "skills"))
    parser.add_argument("--today", help="Fecha AAAA-MM-DD (para pruebas)")
    args = parser.parse_args()

    config, config_path, used_example = load_config(args.config)
    today = datetime.strptime(args.today, DATE_FMT).date() if args.today else date.today()
    skills_dir = Path(args.skills_dir)

    skill_dirs = sorted(
        p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith("_") and (p / "SKILL.md").is_file()
    )
    if not skill_dirs:
        print("ERROR: no se encontraron skills.")
        return 1

    all_oks: list[str] = []
    all_warn: list[str] = []
    all_err: list[str] = []
    for skill_dir in skill_dirs:
        oks, warnings, errors = check_skill(skill_dir, config, today)
        all_oks.extend(oks)
        all_warn.extend(warnings)
        all_err.extend(errors)

    for msg in all_oks:
        print(f"OK     {msg}")
    for msg in all_warn:
        print(f"AVISO  {msg}")
    for msg in all_err:
        print(f"ERROR  {msg}")

    print(f"\nResumen: {len(skill_dirs)} skills, {len(all_oks)} OK, {len(all_warn)} avisos, {len(all_err)} errores.")
    print(f"Config usada: {config_path.name}{' (ejemplo)' if used_example else ''}")
    return 1 if all_err else 0


if __name__ == "__main__":
    raise SystemExit(main())
