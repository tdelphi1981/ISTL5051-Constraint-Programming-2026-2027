"""Week 7's exact production-planning MIP (unmodified data), reused this
week as a fresh, self-contained copy inside hafta10/modeller/, with a
multi-scenario what-if pass (Unit 3) and a MIP sensitivity-attempt versus
fixed-model comparison (Unit 4).
"""

import gurobipy as gp
from gurobipy import GRB

PRODUCTS = ["P1", "P2", "P3"]
PROFIT = {"P1": 40, "P2": 30, "P3": 20}
LABOUR_USE = {"P1": 2, "P2": 4, "P3": 3}
MACHINE_USE = {"P1": 3, "P2": 2, "P3": 1}
LABOUR_BUDGET = 60
MACHINE_BUDGET = 40


def build_model() -> tuple[gp.Model, dict[str, gp.Var]]:
    # BEGIN production_variables
    model = gp.Model("production_planning")
    x = {
        product: model.addVar(vtype=GRB.INTEGER, lb=0, name=product)
        for product in PRODUCTS
    }
    # END production_variables

    # BEGIN production_constraints
    model.addConstr(
        gp.quicksum(LABOUR_USE[p] * x[p] for p in PRODUCTS) <= LABOUR_BUDGET,
        name="labour",
    )
    model.addConstr(
        gp.quicksum(MACHINE_USE[p] * x[p] for p in PRODUCTS) <= MACHINE_BUDGET,
        name="machine",
    )
    # END production_constraints

    model.setObjective(
        gp.quicksum(PROFIT[p] * x[p] for p in PRODUCTS), GRB.MAXIMIZE
    )
    return model, x


def solve() -> tuple[float, dict[str, float]]:
    model, x = build_model()
    # BEGIN production_solve
    model.optimize()
    plan = {product: x[product].X for product in PRODUCTS}
    for product in PRODUCTS:
        print(f"{product}: {plan[product]}")
    print(f"Total profit: {model.ObjVal}")
    # END production_solve
    return model.ObjVal, plan


def scenario_setup() -> gp.Model:
    model, x = build_model()
    model.update()
    # BEGIN production_scenario_setup
    model.NumScenarios = 3
    labour = model.getConstrByName("labour")
    machine = model.getConstrByName("machine")
    model.Params.ScenarioNumber = 1
    labour.ScenNRHS = LABOUR_BUDGET * 1.2
    model.Params.ScenarioNumber = 2
    machine.ScenNRHS = MACHINE_BUDGET * 1.2
    # END production_scenario_setup
    return model


def scenario_solve() -> list[float]:
    model = scenario_setup()
    # BEGIN production_scenario_solve
    model.optimize()
    values = []
    for scenario in range(model.NumScenarios):
        model.Params.ScenarioNumber = scenario
        print(f"Scenario {scenario}: {model.ScenNObjVal}")
        values.append(model.ScenNObjVal)
    # END production_scenario_solve
    return values


def mip_sensitivity_attempt() -> None:
    model, x = build_model()
    model.optimize()
    # BEGIN production_mip_sensitivity_attempt
    labour = model.getConstrByName("labour")
    try:
        print(f"labour Pi: {labour.Pi}")
    except AttributeError as error:
        print(f"labour.Pi raised AttributeError: {error}")
    # END production_mip_sensitivity_attempt


def fixed_model_sensitivity() -> None:
    model, x = build_model()
    model.optimize()
    # BEGIN production_fixed_model_sensitivity
    fixed = model.fixed()
    fixed.optimize()
    for name in ("labour", "machine"):
        c = fixed.getConstrByName(name)
        print(f"{name} Pi (fixed model): {c.Pi}")
    print("Caveat: fixed-model Pi holds the MIP solution's shape fixed.")
    # END production_fixed_model_sensitivity


if __name__ == "__main__":
    solve()
