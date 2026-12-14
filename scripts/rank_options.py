#!/usr/bin/env python3
"""Ranking determinista y explicable de opciones según config/criterios.yaml.

Uso:
    python scripts/rank_options.py --profile ahorro
    python scripts/rank_options.py --profile hipotecas --json
    python scripts/rank_options.py --list-profiles

Decisiones explícitas (también documentadas en config/criterios.yaml):
- Normalización min-max dentro del conjunto de candidatos de cada ejecución.
- Puntuación = suma(peso_i * valor_normalizado_i) / suma(pesos) * 100.
- Si todos los valores de un criterio son iguales, ese criterio reparte 1.0.
- Valores ausentes: "exclude" (por defecto) o "penalize" (0 puntos en el criterio).
- Empates: misma puntuación mostrada comparte posición; el orden de las filas del
  CSV se usa como desempate estable, y el resultado lo marca "tie": true.
- El resultado nunca depende del orden de los argumentos ni de la hora de ejecución.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Permite `python scripts/rank_options.py` desde cualquier directorio.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from load_data import REPO_ROOT, dataset_names, load_config, load_dataset  # noqa: E402

TOLERANCE = 1e-9
DIRECTIONS = {"max": "max", "mayor": "max", "min": "min", "menor": "min"}
POLICIES = {"exclude", "penalize"}


def _safe_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def to_number(value: Any) -> float | None:
    """Convierte a float; devuelve None si está vacío o no es un número válido."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
        return None if number != number else number  # NaN
    text = str(value).strip().replace(" ", "")
    if not text:
        return None
    # Acepta coma decimal si no hay punto: "2,5" -> 2.5
    if "," in text and "." not in text:
        text = text.replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return None


def to_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "sí", "si", "1", "yes"}:
        return True
    if text in {"false", "no", "0"}:
        return False
    return None


def values_equal(raw: Any, expected: Any) -> bool:
    """Igualdad tolerante a CSV (todo texto) vs. YAML (bool/número)."""
    if isinstance(expected, bool):
        return to_bool(raw) is expected
    expected_number = to_number(expected)
    raw_number = to_number(raw)
    if expected_number is not None and raw_number is not None:
        return abs(expected_number - raw_number) <= TOLERANCE
    return str(raw).strip().casefold() == str(expected).strip().casefold()


def row_label(row: dict) -> str:
    return str(row.get("nombre") or row.get("producto") or row.get("producto_id") or "?")


def filter_reason(row: dict, filters: list[dict]) -> str | None:
    """Motivo por el que una fila queda fuera, o None si pasa los filtros."""
    for filt in filters:
        column = filt.get("column")
        if not column:
            return "filtro sin 'column'"
        raw = row.get(column)
        if raw is None or str(raw).strip() == "":
            return f"valor ausente en '{column}'"

        if "equals" in filt and not values_equal(raw, filt["equals"]):
            return f"'{column}' no es igual a {filt['equals']}"

        if "max" in filt or "min" in filt:
            number = to_number(raw)
            if number is None:
                return f"'{column}' no es numérico"
            if "max" in filt and number > float(filt["max"]) + TOLERANCE:
                return f"'{column}'={number:g} supera el máximo {filt['max']:g}"
            if "min" in filt and number < float(filt["min"]) - TOLERANCE:
                return f"'{column}'={number:g} no llega al mínimo {filt['min']:g}"
    return None


def apply_filters(
    rows: list[dict], filters: list[dict]
) -> tuple[list[dict], list[dict]]:
    included, excluded = [], []
    for row in rows:
        reason = filter_reason(row, filters)
        if reason:
            excluded.append({"producto_id": row.get("producto_id", ""), "nombre": row_label(row), "reason": reason})
        else:
            included.append(row)
    return included, excluded


def normalize(values: list[float | None], direction: str) -> list[float | None]:
    present = [value for value in values if value is not None]
    if not present:
        return [None] * len(values)
    low, high = min(present), max(present)
    result: list[float | None] = []
    for value in values:
        if value is None:
            result.append(None)
        elif abs(high - low) <= TOLERANCE:
            result.append(1.0)  # todos iguales: empate técnico, no división por cero
        elif direction == "max":
            result.append((value - low) / (high - low))
        else:
            result.append((high - value) / (high - low))
    return result


def validate_profile(profile: dict) -> None:
    criteria = profile.get("criteria") or []
    if not criteria:
        raise ValueError("El perfil no tiene 'criteria'.")
    for criterion in criteria:
        for key in ("id", "column", "direction", "weight"):
            if key not in criterion:
                raise ValueError(f"Criterio incompleto, falta '{key}': {criterion}")
        if criterion["direction"] not in DIRECTIONS:
            raise ValueError(
                f"direction '{criterion['direction']}' no válido; usa max/mayor o min/menor."
            )
        weight = to_number(criterion["weight"])
        if weight is None or weight < 0:
            raise ValueError(f"Peso no válido en {criterion['id']}: {criterion['weight']}")
    if sum(to_number(c["weight"]) or 0 for c in criteria) <= 0:
        raise ValueError("La suma de pesos debe ser mayor que 0.")
    policy = profile.get("missing_values", "exclude")
    if policy not in POLICIES:
        raise ValueError(f"missing_values debe ser exclude o penalize, no {policy!r}.")


def rank_rows(
    rows: list[dict],
    profile: dict,
    missing_policy: str | None = None,
    profile_name: str = "",
    dataset: str = "",
) -> dict:
    """Calcula el ranking en memoria. Función pura: fácil de testear."""
    validate_profile(profile)
    policy = missing_policy or profile.get("missing_values", "exclude")
    if policy not in POLICIES:
        raise ValueError(f"missing_values debe ser exclude o penalize, no {policy!r}.")

    criteria = profile["criteria"]
    candidates, excluded = apply_filters(rows, profile.get("filters") or [])

    # 1) Detectar ausentes antes de normalizar (política explícita, nunca silenciosa).
    usable: list[dict] = []
    for row in candidates:
        missing = [
            criterion["column"]
            for criterion in criteria
            if to_number(row.get(criterion["column"])) is None
        ]
        if missing and policy == "exclude":
            excluded.append(
                {
                    "producto_id": row.get("producto_id", ""),
                    "nombre": row_label(row),
                    "reason": "valor ausente en "
                    + ", ".join(f"'{column}'" for column in missing)
                    + " (política: exclude)",
                }
            )
            continue
        if missing:
            row = dict(row)
            row["_missing"] = set(missing)
        usable.append(row)

    # 2) Normalizar cada criterio sobre las opciones que compiten.
    normalized: dict[str, list[float | None]] = {}
    for criterion in criteria:
        values = [to_number(row.get(criterion["column"])) for row in usable]
        normalized[criterion["id"]] = normalize(values, DIRECTIONS[criterion["direction"]])

    weight_total = sum(to_number(criterion["weight"]) or 0 for criterion in criteria)

    # 3) Puntuación y desglose por criterio.
    entries: list[dict] = []
    for index, row in enumerate(usable):
        breakdown, total = [], 0.0
        for criteria_index, criterion in enumerate(criteria):
            raw_value = to_number(row.get(criterion["column"]))
            missing_here = raw_value is None
            norm = normalized[criterion["id"]][index]
            if norm is None:
                norm = 0.0 if policy == "penalize" else 0.0
            weight = to_number(criterion["weight"]) or 0.0
            points = (weight / weight_total) * norm * 100 if weight_total else 0.0
            total += points
            breakdown.append(
                {
                    "id": criterion["id"],
                    "label": criterion.get("label", criterion["id"]),
                    "column": criterion["column"],
                    "raw": raw_value,
                    "normalized": round(norm, 4),
                    "weight": weight,
                    "points": round(points, 2),
                    "missing": missing_here,
                }
            )

        entries.append(
            {
                "producto_id": row.get("producto_id", ""),
                "nombre": row_label(row),
                "score": round(total, 2),
                "breakdown": breakdown,
                "_order": index,
            }
        )

    # 4) Orden estable y posiciones con empates (1, 1, 3...).
    entries.sort(key=lambda entry: (-entry["score"], entry["_order"]))
    previous_score: float | None = None
    previous_position = 0
    for index, entry in enumerate(entries, start=1):
        if previous_score is not None and abs(entry["score"] - previous_score) <= TOLERANCE:
            entry["position"] = previous_position
            entry["tie"] = True
            # También marca el primero del grupo de empate.
            if index > 1:
                entries[index - 2]["tie"] = True
        else:
            entry["position"] = index
            entry["tie"] = False
            previous_position = index
            previous_score = entry["score"]
        del entry["_order"]

    return {
        "dataset": dataset,
        "profile": profile_name,
        "missing_values": policy,
        "criteria": [
            {
                "id": criterion["id"],
                "label": criterion.get("label", criterion["id"]),
                "column": criterion["column"],
                "direction": criterion["direction"],
                "weight": to_number(criterion["weight"]),
            }
            for criterion in criteria
        ],
        "filters": profile.get("filters") or [],
        "ranking": entries,
        "excluded": excluded,
    }


def load_criteria(path: Path) -> dict:
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "Falta PyYAML. Instala las dependencias con: python -m pip install -r requirements.txt"
        ) from exc
    if not path.is_file():
        raise SystemExit(f"No existe el fichero de criterios: {path}")
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict) or not isinstance(data.get("profiles"), dict):
        raise SystemExit(f"{path} debe contener una sección 'profiles'.")
    return data


def resolve_criteria_path(config: dict, requested: str | None) -> Path:
    if requested:
        path = Path(requested).expanduser()
        return path if path.is_absolute() else (REPO_ROOT / path)
    ranking = config.get("ranking") or {}
    path = Path(str(ranking.get("criteria", "config/criterios.yaml"))).expanduser()
    return path if path.is_absolute() else (REPO_ROOT / path)


def print_table(result: dict, top: int | None) -> None:
    print(
        f"Perfil: {result['profile']} | Dataset: {result['dataset']} | "
        f"Ausentes: {result['missing_values']}\n"
    )
    print("Criterios y pesos:")
    for criterion in result["criteria"]:
        sentido = "mayor es mejor" if DIRECTIONS[criterion["direction"]] == "max" else "menor es mejor"
        print(
            f"  - {criterion['id']}: {criterion['column']} "
            f"({sentido}, peso {criterion['weight']:g})"
        )
    print()

    ranking = result["ranking"] if top is None else result["ranking"][:top]
    if not ranking:
        print("No hay opciones que cumplan los filtros.")
    else:
        headers = ["Pos", "Producto", "Puntos"] + [c["id"] for c in result["criteria"]]
        rows = []
        for entry in ranking:
            rows.append(
                [
                    str(entry["position"]),
                    entry["nombre"] + (" (empate)" if entry["tie"] else ""),
                    f"{entry['score']:.2f}",
                ]
                + [f"{item['points']:.2f}" for item in entry["breakdown"]]
            )
        widths = [max(len(header), *(len(row[i]) for row in rows)) for i, header in enumerate(headers)]
        print("  ".join(header.ljust(widths[i]) for i, header in enumerate(headers)))
        print("  ".join("-" * width for width in widths))
        for row in rows:
            print("  ".join(value.ljust(widths[i]) for i, value in enumerate(row)))

    if result["excluded"]:
        print("\nExcluidos (motivo explícito):")
        for item in result["excluded"]:
            print(f"  - {item['producto_id']} {item['nombre']}: {item['reason']}")


def main() -> int:
    _safe_stdout()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", help="Ruta a config.yaml (por defecto, la del repo)")
    parser.add_argument("--criteria", help="Ruta a criterios.yaml (por defecto, config/criterios.yaml)")
    parser.add_argument("--profile", help="Perfil de ranking (por defecto, el de config.yaml)")
    parser.add_argument("--dataset", help="Sobrescribe el dataset del perfil")
    parser.add_argument("--json", action="store_true", help="Salida JSON en lugar de tabla")
    parser.add_argument("--top", type=int, help="Muestra solo las N primeras opciones")
    parser.add_argument("--list-profiles", action="store_true", help="Lista perfiles disponibles")
    args = parser.parse_args()

    config, _, _ = load_config(args.config)
    criteria_path = resolve_criteria_path(config, args.criteria)
    criteria = load_criteria(criteria_path)
    profiles = criteria["profiles"]

    if args.list_profiles:
        print("Perfiles disponibles:")
        for name, profile in profiles.items():
            print(f"  - {name}: dataset {profile.get('dataset', '(sin definir)')}")
        return 0

    ranking_cfg = config.get("ranking") or {}
    profile_name = args.profile or ranking_cfg.get("profile") or "ahorro"
    if profile_name not in profiles:
        raise SystemExit(
            f"Perfil '{profile_name}' no existe. Disponibles: {', '.join(profiles)}"
        )
    profile = profiles[profile_name]
    dataset = args.dataset or profile.get("dataset")
    if not dataset:
        raise SystemExit(f"El perfil '{profile_name}' no define 'dataset'.")

    try:
        rows = load_dataset(config, dataset)
        result = rank_rows(rows, profile, profile_name=profile_name, dataset=dataset)
    except (ValueError, SystemExit) as exc:
        raise SystemExit(f"Error: {exc}") from exc

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_table(result, args.top)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
