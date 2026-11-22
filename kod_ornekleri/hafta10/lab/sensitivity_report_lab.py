"""Lab capstone (H5): a small, already-solved LP distinct from every
instance used in the brief -- two study activities sharing a library-
access budget and a study-room budget. Every model-building and
sensitivity-attribute read below is complete and already runs for you;
your task is to fill in the five-point sensitivity report in the TODO
docstring at the bottom, using only the printed Pi/RC/SAObjLow/SAObjUp/
SARHSLow/SARHSUp values.
"""

import gurobipy as gp
from gurobipy import GRB

VALUE = {"study_a": 6, "study_b": 5}
LIBRARY_USE = {"study_a": 2, "study_b": 1}
ROOM_USE = {"study_a": 1, "study_b": 3}
LIBRARY_BUDGET = 10
ROOM_BUDGET = 15


def build_model() -> tuple[gp.Model, dict[str, gp.Var]]:
    # BEGIN lab_sensitivity_variables
    model = gp.Model("sensitivity_report_lab")
    v = {
        activity: model.addVar(vtype=GRB.CONTINUOUS, lb=0, name=activity)
        for activity in VALUE
    }
    # END lab_sensitivity_variables

    # BEGIN lab_sensitivity_constraints
    model.addConstr(
        gp.quicksum(LIBRARY_USE[a] * v[a] for a in VALUE) <= LIBRARY_BUDGET,
        name="library",
    )
    model.addConstr(
        gp.quicksum(ROOM_USE[a] * v[a] for a in VALUE) <= ROOM_BUDGET,
        name="room",
    )
    # END lab_sensitivity_constraints

    model.setObjective(gp.quicksum(VALUE[a] * v[a] for a in VALUE), GRB.MAXIMIZE)
    return model, v


def solve_and_read_sensitivity() -> None:
    model, v = build_model()
    # BEGIN lab_sensitivity_solve
    model.optimize()
    for activity in VALUE:
        print(f"{activity}: {v[activity].X}")
    print(f"Objective: {model.ObjVal}")
    for name in ("library", "room"):
        c = model.getConstrByName(name)
        print(f"{name} Pi: {c.Pi}  SARHS: [{c.SARHSLow}, {c.SARHSUp}]")
    for activity in VALUE:
        var = v[activity]
        print(f"{activity} RC: {var.RC}  SAObj: [{var.SAObjLow}, {var.SAObjUp}]")
    # END lab_sensitivity_solve


def sensitivity_report() -> None:
    """TODO -- five-point sensitivity report (Unit 4's checklist).

    1. Optimal solution and objective value:
    2. Every binding constraint (Pi != 0): shadow price and
       [SARHSLow, SARHSUp]:
    3. Every non-binding constraint (Pi == 0), stated explicitly:
    4. Any variable with a nonzero reduced cost and the objective-
       coefficient change that would bring it into the solution:
    5. MIP or degeneracy flag: does either caveat apply here, and why
       or why not?
    """


if __name__ == "__main__":
    solve_and_read_sensitivity()
