"""Tests del ranking determinista (solo biblioteca estándar: unittest)."""

from __future__ import annotations

import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
import sys

sys.path.insert(0, str(REPO_ROOT))

from scripts.rank_options import normalize, rank_rows  # noqa: E402


def row(producto_id, nombre, tin, plazo, riesgo, **extra):
    data = {"producto_id": producto_id, "nombre": nombre, "tin_anual_pct": tin,
            "plazo_meses": plazo, "riesgo_nivel": riesgo}
    data.update(extra)
    return data


PROFILE = {
    "dataset": "catalogo_productos",
    "filters": [],
    "criteria": [
        {"id": "rentabilidad", "column": "tin_anual_pct", "direction": "max", "weight": 0.5},
        {"id": "plazo", "column": "plazo_meses", "direction": "min", "weight": 0.3},
        {"id": "riesgo", "column": "riesgo_nivel", "direction": "min", "weight": 0.2},
    ],
}


class RankingTests(unittest.TestCase):
    def test_resultado_conocido_y_desglose(self):
        rows = [
            row("A", "Alfa", "3.0", "12", "1"),
            row("B", "Beta", "1.0", "24", "2"),
            row("C", "Gamma", "2.0", "12", "3"),
        ]
        result = rank_rows(rows, PROFILE)

        self.assertEqual([e["producto_id"] for e in result["ranking"]], ["A", "C", "B"])
        self.assertEqual([e["score"] for e in result["ranking"]], [100.0, 55.0, 10.0])
        self.assertEqual([e["position"] for e in result["ranking"]], [1, 2, 3])
        self.assertEqual([b["points"] for b in result["ranking"][0]["breakdown"]], [50.0, 30.0, 20.0])
        self.assertFalse(any(e["tie"] for e in result["ranking"]))
        self.assertEqual(result["excluded"], [])

    def test_empate_comparte_posicion(self):
        rows = [
            row("A", "Alfa", "2.0", "12", "1"),
            row("B", "Beta", "2.0", "12", "1"),
            row("C", "Gamma", "1.0", "24", "3"),
        ]
        result = rank_rows(rows, PROFILE)

        first, second, third = result["ranking"]
        self.assertEqual(first["score"], 100.0)
        self.assertEqual(second["score"], 100.0)
        self.assertEqual([first["position"], second["position"], third["position"]], [1, 1, 3])
        self.assertTrue(first["tie"])
        self.assertTrue(second["tie"])
        self.assertFalse(third["tie"])

    def test_valor_ausente_excluir_lo_dice(self):
        rows = [
            row("A", "Alfa", "2.0", "12", "1"),
            row("M", "Sin tipo", "", "12", "1"),
        ]
        result = rank_rows(rows, PROFILE, missing_policy="exclude")

        self.assertEqual([e["producto_id"] for e in result["ranking"]], ["A"])
        self.assertEqual(len(result["excluded"]), 1)
        self.assertEqual(result["excluded"][0]["producto_id"], "M")
        self.assertIn("valor ausente", result["excluded"][0]["reason"])
        self.assertIn("exclude", result["excluded"][0]["reason"])

    def test_valor_ausente_penalizar(self):
        rows = [
            row("A", "Alfa", "2.0", "12", "1"),
            row("M", "Sin tipo", None, "12", "1"),
        ]
        result = rank_rows(rows, PROFILE, missing_policy="penalize")

        self.assertEqual([e["producto_id"] for e in result["ranking"]], ["A", "M"])
        penalized = result["ranking"][1]
        self.assertEqual(penalized["score"], 50.0)  # pierde los 50 puntos de rentabilidad
        self.assertTrue(penalized["breakdown"][0]["missing"])
        self.assertEqual(penalized["breakdown"][0]["normalized"], 0.0)
        self.assertEqual(result["excluded"], [])

    def test_cambiar_pesos_cambia_el_orden(self):
        rows = [
            row("A", "Más rentable", "3.0", "12", "3"),
            row("B", "Más seguro", "1.0", "12", "1"),
        ]
        rentabilidad_primero = {
            "criteria": [
                {"id": "rentabilidad", "column": "tin_anual_pct", "direction": "max", "weight": 0.8},
                {"id": "riesgo", "column": "riesgo_nivel", "direction": "min", "weight": 0.2},
            ]
        }
        riesgo_primero = {
            "criteria": [
                {"id": "rentabilidad", "column": "tin_anual_pct", "direction": "max", "weight": 0.2},
                {"id": "riesgo", "column": "riesgo_nivel", "direction": "min", "weight": 0.8},
            ]
        }

        order_a = [e["producto_id"] for e in rank_rows(rows, rentabilidad_primero)["ranking"]]
        order_b = [e["producto_id"] for e in rank_rows(rows, riesgo_primero)["ranking"]]

        self.assertEqual(order_a, ["A", "B"])
        self.assertEqual(order_b, ["B", "A"])

    def test_filtros_excluyen_con_motivo(self):
        rows = [
            row("OK", "Válido", "2.0", "12", "1", disponible="true", importe_minimo_eur="1000"),
            row("CARO", "Mínimo alto", "2.0", "12", "1", disponible="true", importe_minimo_eur="50000"),
            row("CERRADO", "No disponible", "2.0", "12", "1", disponible="false", importe_minimo_eur="1000"),
        ]
        profile = {
            "filters": [
                {"column": "disponible", "equals": True},
                {"column": "importe_minimo_eur", "max": 10000},
            ],
            "criteria": PROFILE["criteria"],
        }
        result = rank_rows(rows, profile)

        self.assertEqual([e["producto_id"] for e in result["ranking"]], ["OK"])
        reasons = {e["producto_id"]: e["reason"] for e in result["excluded"]}
        self.assertIn("supera el máximo", reasons["CARO"])
        self.assertIn("no es igual", reasons["CERRADO"])

    def test_normalizar_todos_iguales_reparte_uno(self):
        self.assertEqual(normalize([2.0, 2.0, None], "max"), [1.0, 1.0, None])


if __name__ == "__main__":
    unittest.main()
