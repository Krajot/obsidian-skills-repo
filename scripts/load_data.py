#!/usr/bin/env python3
"""Carga los datos configurados en config.yaml (o config.example.yaml).

Uso:
    python scripts/load_data.py --check
    python scripts/load_data.py --dataset catalogo_productos --limit 5

Regla de la demo: las skills nunca usan rutas fijas. Referencian una clave
(`data.catalogo_productos`) y este script resuelve la ruta real en cada máquina.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_NAME = "config.yaml"
EXAMPLE_NAME = "config.example.yaml"
EXCEL_SUFFIXES = {".xlsx", ".xlsm", ".xls"}


def _safe_stdout() -> None:
    """Evita errores de acentos en consolas Windows antiguas (cp1252/437)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):  # consola o stream no reconfigurable
            pass


def load_config(path: str | None = None) -> tuple[dict, Path, bool]:
    """Devuelve (config, ruta_usada, se_usó_el_ejemplo).

    Si no existe config.yaml se usa config.example.yaml y se avisa por stderr,
    para que la demo funcione recién clonada sin pasos ocultos.
    """
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover - depende del entorno
        raise SystemExit(
            "Falta PyYAML. Instala las dependencias con: "
            "python -m pip install -r requirements.txt"
        ) from exc

    if path:
        config_path = Path(path).expanduser()
        if not config_path.is_file():
            raise SystemExit(f"No existe el fichero de configuración: {config_path}")
        used_example = False
    else:
        config_path = REPO_ROOT / CONFIG_NAME
        used_example = not config_path.is_file()
        if used_example:
            config_path = REPO_ROOT / EXAMPLE_NAME

    if not config_path.is_file():
        raise SystemExit(
            f"No existe {CONFIG_NAME} ni {EXAMPLE_NAME} en {REPO_ROOT}"
        )

    with config_path.open(encoding="utf-8") as handle:
        config = yaml.safe_load(handle) or {}
    if not isinstance(config, dict):
        raise SystemExit(f"El fichero {config_path} no contiene un objeto YAML válido.")

    if used_example:
        print(
            f"Aviso: no hay {CONFIG_NAME}; se usa {config_path.name}. "
            f"Copia {EXAMPLE_NAME} a {CONFIG_NAME} para personalizar tus rutas.",
            file=sys.stderr,
        )
    return config, config_path, used_example


def dataset_names(config: dict) -> list[str]:
    """Claves de datos configuradas (todo menos base_path)."""
    data = config.get("data") or {}
    return sorted(key for key in data if key != "base_path")


def resolve_data_path(config: dict, dataset: str) -> Path:
    """Resuelve data.base_path + nombre del fichero del dataset."""
    data = config.get("data") or {}
    if dataset not in data or dataset == "base_path":
        disponibles = ", ".join(dataset_names(config)) or "(ninguno)"
        raise SystemExit(f"Dataset '{dataset}' no configurado. Disponibles: {disponibles}")

    base = Path(str(data.get("base_path", "./data/sample"))).expanduser()
    if not base.is_absolute():
        base = (REPO_ROOT / base).resolve()

    filename = Path(str(data[dataset])).expanduser()
    return filename if filename.is_absolute() else base / filename


def read_table(path: Path) -> list[dict]:
    """Lee CSV con la biblioteca estándar o Excel con pandas/openpyxl."""
    if not path.is_file():
        raise FileNotFoundError(path)

    suffix = path.suffix.lower()
    if suffix == ".csv":
        # utf-8-sig tolera el BOM que añade Excel al guardar CSV.
        with path.open(encoding="utf-8-sig", newline="") as handle:
            return [row for row in csv.DictReader(handle)]

    if suffix in EXCEL_SUFFIXES:
        try:
            import pandas as pd
        except ImportError as exc:  # pragma: no cover - depende del entorno
            raise SystemExit(
                "Para leer Excel instala pandas y openpyxl: "
                "python -m pip install -r requirements.txt"
            ) from exc
        frame = pd.read_excel(path)
        # NaN -> "" para que el ranking trate los ausentes de forma explícita.
        frame = frame.where(pd.notna(frame), "")
        return frame.to_dict(orient="records")

    raise SystemExit(f"Formato no soportado: {path.name} (usa CSV, XLSX o XLS)")


def load_dataset(config: dict, dataset: str) -> list[dict]:
    """Atajo usado por rank_options.py."""
    return read_table(resolve_data_path(config, dataset))


def check_config(config: dict) -> bool:
    """Verifica que todos los datasets configurados existen y se leen."""
    names = dataset_names(config)
    if not names:
        print("ERROR: no hay datasets configurados en la sección data.")
        return False

    all_ok = True
    print("Comprobando datos configurados:\n")
    for name in names:
        try:
            path = resolve_data_path(config, name)
            rows = read_table(path)
        except SystemExit as exc:
            print(f"  ERROR  {name}: {exc}")
            all_ok = False
            continue
        except Exception as exc:  # noqa: BLE001 - queremos seguir con el resto
            print(f"  ERROR  {name}: {exc}")
            all_ok = False
            continue

        columns = list(rows[0].keys()) if rows else []
        print(f"  OK     {name}: {path}")
        print(f"         {len(rows)} filas, {len(columns)} columnas")
        if not rows:
            print("         Aviso: el fichero no tiene filas de datos.")

    print("\nResultado:", "todo correcto" if all_ok else "hay errores que corregir")
    return all_ok


def preview(config: dict, dataset: str, limit: int) -> None:
    rows = load_dataset(config, dataset)
    path = resolve_data_path(config, dataset)
    print(f"{dataset}: {path} ({len(rows)} filas)\n")
    if not rows:
        return
    columns = list(rows[0].keys())
    print(" | ".join(columns))
    print("-+-".join("-" * len(column) for column in columns))
    for row in rows[: max(limit, 0)]:
        print(" | ".join(str(row.get(column, "")) for column in columns))


def main() -> int:
    _safe_stdout()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", help="Ruta a config.yaml (por defecto, la del repo)")
    parser.add_argument("--check", action="store_true", help="Verifica todos los datasets")
    parser.add_argument("--dataset", help="Muestra una vista previa de un dataset")
    parser.add_argument("--limit", type=int, default=5, help="Filas a mostrar (5)")
    args = parser.parse_args()

    config, _, _ = load_config(args.config)

    if args.check:
        return 0 if check_config(config) else 1
    if args.dataset:
        preview(config, args.dataset, args.limit)
        return 0

    names = ", ".join(dataset_names(config)) or "(ninguno)"
    parser.print_help()
    print(f"\nDatasets configurados: {names}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
