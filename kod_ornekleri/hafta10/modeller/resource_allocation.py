"""Unit 2's two-activity resource-allocation instance: maximize research
value subject to shared computing-hours and staff-hours budgets, solved
as a continuous LP, with a full sensitivity read, a parametric sweep of
the computing-hours budget, and a multi-scenario what-if pass.
"""

import csv

import gurobipy as gp
from gurobipy import GRB

VALUE = {"h1": 5, "h2": 4}
COMPUTING_USE = {"h1": 2, "h2": 3}
STAFF_USE = {"h1": 4, "h2": 1}
COMPUTING_BUDGET = 12
STAFF_BUDGET = 10


def build_model() -> tuple[gp.Model, dict[str, gp.Var]]:
    # BEGIN resource_variables
    model = gp.Model("resource_allocation")
    h = {
        activity: model.addVar(vtype=GRB.CONTINUOUS, lb=0, name=activity)
        for activity in VALUE
    }
    # END resource_variables

    # BEGIN resource_constraints
    model.addConstr(
        gp.quicksum(COMPUTING_USE[a] * h[a] for a in VALUE) <= COMPUTING_BUDGET,
        name="computing",
    )
    model.addConstr(
        gp.quicksum(STAFF_USE[a] * h[a] for a in VALUE) <= STAFF_BUDGET,
        name="staff",
    )
    # END resource_constraints

    model.setObjective(gp.quicksum(VALUE[a] * h[a] for a in VALUE), GRB.MAXIMIZE)
    return model, h


def solve() -> tuple[float, dict[str, float]]:
    model, h = build_model()
    # BEGIN resource_solve
    model.optimize()
    hours = {activity: h[activity].X for activity in VALUE}
    for activity in VALUE:
        print(f"{activity}: {hours[activity]}")
    print(f"Total value: {model.ObjVal}")
    # END resource_solve
    return model.ObjVal, hours


def sensitivity() -> None:
    model, h = build_model()
    model.optimize()
    # BEGIN resource_sensitivity_read
    for name in ("computing", "staff"):
        c = model.getConstrByName(name)
        print(f"{name} Pi: {c.Pi}  SARHS: [{c.SARHSLow}, {c.SARHSUp}]")
    for activity in VALUE:
        v = h[activity]
        print(f"{activity} RC: {v.RC}  SAObj: [{v.SAObjLow}, {v.SAObjUp}]")
    # END resource_sensitivity_read


def parametric_sweep(budgets: list[float]) -> list[tuple[float, float]]:
    # BEGIN resource_parametric_sweep
    rows = []
    for budget in budgets:
        model, h = build_model()
        model.update()
        model.getConstrByName("computing").RHS = budget
        model.optimize()
        rows.append((budget, model.ObjVal))
    return rows
    # END resource_parametric_sweep


def write_parametric_sweep_csv(path: str, budgets: list[float]) -> None:
    rows = parametric_sweep(budgets)
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["budget", "objective"], lineterminator="\n"
        )
        writer.writeheader()
        for budget, objective in rows:
            writer.writerow({"budget": budget, "objective": objective})


def scenario_setup() -> gp.Model:
    model, h = build_model()
    model.update()
    # BEGIN resource_scenario_setup
    model.NumScenarios = 3
    computing = model.getConstrByName("computing")
    staff = model.getConstrByName("staff")
    model.Params.ScenarioNumber = 1
    computing.ScenNRHS = COMPUTING_BUDGET * 1.2
    model.Params.ScenarioNumber = 2
    staff.ScenNRHS = STAFF_BUDGET * 1.2
    # END resource_scenario_setup
    return model


def scenario_solve() -> list[float]:
    model = scenario_setup()
    # BEGIN resource_scenario_solve
    model.optimize()
    values = []
    for scenario in range(model.NumScenarios):
        model.Params.ScenarioNumber = scenario
        print(f"Scenario {scenario}: {model.ScenNObjVal}")
        values.append(model.ScenNObjVal)
    # END resource_scenario_solve
    return values


if __name__ == "__main__":
    solve()
