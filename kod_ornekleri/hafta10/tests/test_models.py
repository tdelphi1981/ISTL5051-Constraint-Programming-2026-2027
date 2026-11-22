"""Pytest gate for Week 10: every gurobipy model in modeller/ solves, and
each result is checked against the values worked out by hand in the
brief (diet, resource allocation, degenerate LP) or, for production
planning, against Week 7's exact regression value plus a weak
solver-independent sanity check on the two new scenarios.
"""

import sys
from pathlib import Path

import pytest

gp = pytest.importorskip("gurobipy")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "modeller"))

import degenerate_lp  # noqa: E402
import diet  # noqa: E402
import production_planning  # noqa: E402
import resource_allocation as ra  # noqa: E402


def test_diet_optimum_and_shadow_prices() -> None:
    model, x = diet.build_model()
    model.optimize()
    assert model.ObjVal == pytest.approx(13.0)
    protein = model.getConstrByName("protein")
    vitamin = model.getConstrByName("vitamin")
    assert protein.Pi == pytest.approx(1.4)
    assert vitamin.Pi == pytest.approx(0.2)


def test_resource_allocation_optimum_and_ranging() -> None:
    model, h = ra.build_model()
    model.optimize()
    assert model.ObjVal == pytest.approx(20.2)
    computing = model.getConstrByName("computing")
    assert computing.SARHSLow == pytest.approx(5.0)
    assert computing.SARHSUp == pytest.approx(30.0)


def test_production_planning_baseline_matches_week7_and_scenarios_do_not_worsen() -> (
    None
):
    values = production_planning.scenario_solve()
    baseline, scenario_b, scenario_c = values
    assert baseline == pytest.approx(620.0)
    assert scenario_b >= 620.0
    assert scenario_c >= 620.0


def test_degenerate_lp_optimum_and_ranging_collapse() -> None:
    model, x = degenerate_lp.build_model()
    model.optimize()
    assert model.ObjVal == pytest.approx(18.0)
    c1 = model.getConstrByName("c1")
    c2 = model.getConstrByName("c2")
    widths = [
        min(c.SARHSUp - c.RHS, c.RHS - c.SARHSLow) for c in (c1, c2)
    ]
    assert min(widths) == pytest.approx(0.0)
