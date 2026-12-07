"""Unit 3's small, hand-traced logic-based Benders decomposition (LBBD)
demo, reused on Unit 1's exact six-course, three-slot, capacity-2-room
instance. The gurobipy master problem sees only the seven conflict pairs
and minimizes total slot index; it has no notion of the shared room's
capacity-2 resource. The subproblem checks that resource against the
master's proposed slot assignment and, when it is violated, reports the
offending group; the driver loop turns that report into a cut and
re-solves the master, bounded at three rounds (design doc: small
hand-traced demo, not a general-purpose Benders solver).
"""

import gurobipy as gp
from gurobipy import GRB

COURSES = ["C1", "C2", "C3", "C4", "C5", "C6"]
NUM_SLOTS = 3
CONFLICTS = [
    ("C1", "C2"), ("C2", "C3"), ("C1", "C3"),
    ("C3", "C4"), ("C4", "C5"), ("C5", "C6"), ("C6", "C1"),
]
ROOM_CAPACITY = 2
MAX_ROUNDS = 3


def build_master(cuts: list[tuple[str, ...]]) -> tuple[gp.Model, gp.tupledict]:
    # BEGIN lbbd_master_model
    model = gp.Model("lbbd_master")
    x = model.addVars(COURSES, range(NUM_SLOTS), vtype=GRB.BINARY, name="x")
    for course in COURSES:
        model.addConstr(gp.quicksum(x[course, s] for s in range(NUM_SLOTS)) == 1)
    for course_a, course_b in CONFLICTS:
        for s in range(NUM_SLOTS):
            model.addConstr(x[course_a, s] + x[course_b, s] <= 1)
    for group in cuts:
        for s in range(NUM_SLOTS):
            model.addConstr(gp.quicksum(x[c, s] for c in group) <= ROOM_CAPACITY)
    model.setObjective(
        gp.quicksum(s * x[c, s] for c in COURSES for s in range(NUM_SLOTS)), GRB.MINIMIZE
    )
    return model, x
    # END lbbd_master_model


def solve_master(cuts: list[tuple[str, ...]]) -> tuple[float, dict[str, int]]:
    # BEGIN lbbd_master_solve
    model, x = build_master(cuts)
    model.optimize()
    slot_of = {
        course: next(s for s in range(NUM_SLOTS) if x[course, s].X > 0.5)
        for course in COURSES
    }
    return model.ObjVal, slot_of
    # END lbbd_master_solve


def subproblem_check(slot_of: dict[str, int]) -> list[str] | None:
    # BEGIN lbbd_subproblem_check
    for s in range(NUM_SLOTS):
        group = [course for course in COURSES if slot_of[course] == s]
        if len(group) > ROOM_CAPACITY:
            return group
    return None
    # END lbbd_subproblem_check


def add_cut(
    cuts: list[tuple[str, ...]], offending_group: list[str]
) -> list[tuple[str, ...]]:
    # BEGIN lbbd_add_cut
    cuts.append(tuple(offending_group))
    return cuts
    # END lbbd_add_cut


def run_lbbd() -> list[dict]:
    # BEGIN lbbd_loop
    cuts: list[tuple[str, ...]] = []
    rounds = []
    for round_num in range(1, MAX_ROUNDS + 1):
        objective, slot_of = solve_master(cuts)
        offending = subproblem_check(slot_of)
        print(f"Round {round_num}: objective={objective} slots={slot_of}")
        entry = {"round": round_num, "objective": objective, "slot_of": slot_of, "offending": offending}
        if offending is None:
            print(f"Round {round_num}: subproblem accepts, no violation")
            rounds.append(entry)
            break
        print(f"Round {round_num}: subproblem rejects {offending} (over capacity {ROOM_CAPACITY})")
        cuts = add_cut(cuts, offending)
        print(f"Round {round_num}: cut added for {offending}")
        rounds.append(entry)
    return rounds
    # END lbbd_loop


if __name__ == "__main__":
    run_lbbd()
