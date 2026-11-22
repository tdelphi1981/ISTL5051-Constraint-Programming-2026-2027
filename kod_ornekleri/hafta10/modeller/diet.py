"""Unit 1's grain/dairy diet instance: minimize cost subject to protein
and vitamin requirements, solved as a continuous LP, then read back its
shadow prices as a check against the hand-derived complementary-slackness
values (1.4, 0.2).
"""

import gurobipy as gp
from gurobipy import GRB

COST = {"grain": 2, "dairy": 3}
PROTEIN_USE = {"grain": 1, "dairy": 2}
VITAMIN_USE = {"grain": 3, "dairy": 1}
PROTEIN_MIN = 8
VITAMIN_MIN = 9


def build_model() -> tuple[gp.Model, dict[str, gp.Var]]:
    # BEGIN diet_variables
    model = gp.Model("diet")
    x = {
        food: model.addVar(vtype=GRB.CONTINUOUS, lb=0, name=food)
        for food in COST
    }
    # END diet_variables

    # BEGIN diet_constraints
    model.addConstr(
        gp.quicksum(PROTEIN_USE[f] * x[f] for f in COST) >= PROTEIN_MIN,
        name="protein",
    )
    model.addConstr(
        gp.quicksum(VITAMIN_USE[f] * x[f] for f in COST) >= VITAMIN_MIN,
        name="vitamin",
    )
    # END diet_constraints

    model.setObjective(gp.quicksum(COST[f] * x[f] for f in COST), GRB.MINIMIZE)
    return model, x


def solve() -> tuple[float, dict[str, float]]:
    model, x = build_model()
    # BEGIN diet_solve
    model.optimize()
    amounts = {food: x[food].X for food in COST}
    for food in COST:
        print(f"{food}: {amounts[food]}")
    print(f"Total cost: {model.ObjVal}")
    # END diet_solve
    return model.ObjVal, amounts


def sensitivity() -> tuple[gp.Model, dict[str, gp.Var]]:
    model, x = build_model()
    model.optimize()
    # BEGIN diet_sensitivity_read
    protein = model.getConstrByName("protein")
    vitamin = model.getConstrByName("vitamin")
    print(f"protein Pi: {protein.Pi}")
    print(f"vitamin Pi: {vitamin.Pi}")
    for food in COST:
        print(f"{food} RC: {x[food].RC}")
    # END diet_sensitivity_read
    return model, x


if __name__ == "__main__":
    solve()
