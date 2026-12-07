"""Lab starter: a fresh seven-course, four-slot exam timetabling variant
(L1-L7, not Unit 1's six-course, three-slot C1-C6 instance, so it cannot
be solved by copying Unit 1's answer). The interval variables and the
AddNoOverlap conflict constraints are already in place, but the shared
exam hall's room-capacity rule (capacity 2, same as Unit 1) is missing.
Add the missing AddCumulative call where the TODO below says to, then
re-run this script.
"""

from ortools.sat.python import cp_model

COURSES = ["L1", "L2", "L3", "L4", "L5", "L6", "L7"]
NUM_SLOTS = 4
CONFLICTS = [
    ("L1", "L2"), ("L2", "L3"), ("L1", "L3"),
    ("L3", "L4"), ("L4", "L5"), ("L5", "L6"), ("L6", "L1"),
    ("L6", "L7"), ("L7", "L2"),
]
ROOM_CAPACITY = 2


def build_intervals(model: cp_model.CpModel):
    # BEGIN timetabling_lab_intervals
    starts = {}
    intervals = {}
    for course in COURSES:
        start = model.NewIntVar(0, NUM_SLOTS - 1, f"start_{course}")
        end = model.NewIntVar(0, NUM_SLOTS, f"end_{course}")
        interval = model.NewIntervalVar(start, 1, end, f"interval_{course}")
        starts[course] = start
        intervals[course] = interval
    return starts, intervals
    # END timetabling_lab_intervals


def add_conflict_constraints(model: cp_model.CpModel, intervals) -> None:
    # BEGIN timetabling_lab_conflicts
    for course_a, course_b in CONFLICTS:
        model.AddNoOverlap([intervals[course_a], intervals[course_b]])
    # END timetabling_lab_conflicts


def add_room_capacity(model: cp_model.CpModel, intervals) -> None:
    # TODO: add the missing room-capacity constraint here -- one
    # model.AddCumulative call over every course's interval, demand 1
    # each, capacity ROOM_CAPACITY (the same pattern Unit 1's
    # course_exam_timetabling.py uses for its own six-course instance).
    pass


def solve():
    model = cp_model.CpModel()
    starts, intervals = build_intervals(model)
    add_conflict_constraints(model, intervals)
    add_room_capacity(model, intervals)

    # BEGIN timetabling_lab_solve
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 42
    status = solver.Solve(model)
    print(f"Status: {solver.StatusName(status)}")
    slot_of = {course: solver.Value(starts[course]) for course in COURSES}
    for course in COURSES:
        print(f"{course}: slot S{slot_of[course] + 1}")
    for slot in range(NUM_SLOTS):
        in_slot = [c for c in COURSES if slot_of[c] == slot]
        print(f"S{slot + 1}: {len(in_slot)} course(s) -> {in_slot}")
    # END timetabling_lab_solve
    return solver, starts, slot_of


if __name__ == "__main__":
    solve()
