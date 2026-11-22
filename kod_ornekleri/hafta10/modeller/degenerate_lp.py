"""Unit 4's purpose-built degenerate LP: maximize 3x1 + 9x2 subject to
x1 + 4x2 <= 8 and x1 + 2x2 <= 4. Three constraints (both general ones
plus x1 >= 0) are tight at the optimal vertex (0, 2), a textbook
degenerate optimum whose reported shadow prices are only one valid
choice among several.
"""

import gurobipy as gp
from gurobipy import GRB


def build_model() -> tuple[gp.Model, dict[str, gp.Var]]:
    # BEGIN degenerate_variables
    model = gp.Model("degenerate_lp")
    x = {
        var: model.addVar(vtype=GRB.CONTINUOUS, lb=0, name=var)
        for var in ("x1", "x2")
    }
    # END degenerate_variables

    # BEGIN degenerate_constraints
    model.addConstr(x["x1"] + 4 * x["x2"] <= 8, name="c1")
    model.addConstr(x["x1"] + 2 * x["x2"] <= 4, name="c2")
    # END degenerate_constraints

    model.setObjective(3 * x["x1"] + 9 * x["x2"], GRB.MAXIMIZE)
    return model, x


def solve() -> tuple[float, dict[str, float]]:
    model, x = build_model()
    # BEGIN degenerate_solve
    model.optimize()
    point = {var: x[var].X for var in x}
    print(f"x1: {point['x1']}  x2: {point['x2']}")
    print(f"Objective: {model.ObjVal}")
    # END degenerate_solve
    return model.ObjVal, point


def sensitivity() -> None:
    model, x = build_model()
    model.optimize()
    # BEGIN degenerate_sensitivity_read
    for name in ("c1", "c2"):
        c = model.getConstrByName(name)
        width = min(c.SARHSUp - c.RHS, c.RHS - c.SARHSLow)
        print(f"{name} Pi: {c.Pi}  SARHS: [{c.SARHSLow}, {c.SARHSUp}]")
        print(f"{name} nearest-boundary distance: {width}")
    # END degenerate_sensitivity_read


if __name__ == "__main__":
    solve()
