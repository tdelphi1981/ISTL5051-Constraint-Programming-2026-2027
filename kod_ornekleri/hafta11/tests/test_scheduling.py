"""Pytest gate for Week 11: every scheduling model actually solves, and
each result is checked against a hand-verified or literature-published
property from the brief (the toy instance's makespan of 5 and the
resource-capacity reasoning behind it, ft06's proven optimum of 55,
ft10's feasible upper bound of >= 930 under a 60-second time limit, and
the RCPSP model's precedence and resource-capacity feasibility).
"""

import sys
from pathlib import Path

from ortools.sat.python import cp_model

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "modeller"))

import jobshop_ft06  # noqa: E402
import jobshop_ft10  # noqa: E402
import rcpsp_toy  # noqa: E402
import toy_scheduling  # noqa: E402


def test_toy_scheduling_optimal_makespan_is_five() -> None:
    solver, _starts, _intervals, makespan = toy_scheduling.solve()
    assert solver.StatusName() == "OPTIMAL"
    assert makespan == 5


def test_toy_scheduling_t1_and_t2_never_overlap() -> None:
    solver, starts, intervals, _makespan = toy_scheduling.solve()
    t1_start = solver.Value(starts["T1"])
    t1_end = solver.Value(intervals["T1"].EndExpr())
    t2_start = solver.Value(starts["T2"])
    t2_end = solver.Value(intervals["T2"].EndExpr())
    assert t1_end <= t2_start or t2_end <= t1_start


def test_ft06_optimal_makespan_is_fifty_five() -> None:
    solver, status, _job_intervals, makespan = jobshop_ft06.solve()
    assert status == cp_model.OPTIMAL
    assert solver.StatusName() == "OPTIMAL"
    assert makespan == 55


def test_ft10_reports_a_valid_upper_bound_at_or_above_the_optimum() -> None:
    solver, status, makespan = jobshop_ft10.solve(time_limit_seconds=60.0)
    assert status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    assert solver.StatusName() in ("OPTIMAL", "FEASIBLE")
    assert makespan >= 930


def test_rcpsp_respects_precedence_and_resource_capacity() -> None:
    solver, status, starts, intervals, _makespan = rcpsp_toy.solve()
    assert status in (cp_model.OPTIMAL, cp_model.FEASIBLE)

    for activity in rcpsp_toy.RCPSP_ACTIVITIES:
        for pred_id in activity["predecessors"]:
            pred_end = solver.Value(intervals[pred_id].EndExpr())
            successor_start = solver.Value(starts[activity["id"]])
            assert pred_end <= successor_start

    horizon = max(solver.Value(intervals[a["id"]].EndExpr()) for a in rcpsp_toy.RCPSP_ACTIVITIES)
    for instant in range(horizon):
        total_demand = sum(
            activity["demand"]
            for activity in rcpsp_toy.RCPSP_ACTIVITIES
            if solver.Value(starts[activity["id"]]) <= instant < solver.Value(intervals[activity["id"]].EndExpr())
        )
        assert total_demand <= rcpsp_toy.RESOURCE_CAPACITY
