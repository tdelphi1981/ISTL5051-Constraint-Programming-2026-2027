"""Unit 1's exact six-course, three-slot, capacity-2-room exam timetabling
instance. Seven shared-student conflict pairs -- a C1-C2-C3 triangle plus
a C3-C4-C5-C6-C1 path closing a six-cycle -- become seven AddNoOverlap
calls; the single shared exam hall, usable by two rooms at once, becomes
one AddCumulative call over all six courses. The hand-verified assignment
C1=S1, C2=S2, C3=S3, C4=S1, C5=S2, C6=S3 satisfies every conflict pair and
fills every slot to exactly capacity (2 of 2), with no slack.
"""

from ortools.sat.python import cp_model

COURSES = ["C1", "C2", "C3", "C4", "C5", "C6"]
NUM_SLOTS = 3
CONFLICTS = [
    ("C1", "C2"), ("C2", "C3"), ("C1", "C3"),
    ("C3", "C4"), ("C4", "C5"), ("C5", "C6"), ("C6", "C1"),
]
ROOM_CAPACITY = 2


def build_intervals(model: cp_model.CpModel):
    # BEGIN timetabling_intervals
    starts = {}
    intervals = {}
    for course in COURSES:
        start = model.NewIntVar(0, NUM_SLOTS - 1, f"start_{course}")
        end = model.NewIntVar(0, NUM_SLOTS, f"end_{course}")
        interval = model.NewIntervalVar(start, 1, end, f"interval_{course}")
        starts[course] = start
        intervals[course] = interval
    return starts, intervals
    # END timetabling_intervals


def add_conflict_constraints(model: cp_model.CpModel, intervals) -> None:
    # BEGIN timetabling_conflict_nooverlap
    for course_a, course_b in CONFLICTS:
        model.AddNoOverlap([intervals[course_a], intervals[course_b]])
    # END timetabling_conflict_nooverlap


def add_room_capacity(model: cp_model.CpModel, intervals) -> None:
    # BEGIN timetabling_room_cumulative
    ordered = [intervals[course] for course in COURSES]
    demands = [1] * len(COURSES)
    model.AddCumulative(ordered, demands, ROOM_CAPACITY)
    # END timetabling_room_cumulative


def solve():
    model = cp_model.CpModel()
    starts, intervals = build_intervals(model)
    add_conflict_constraints(model, intervals)
    add_room_capacity(model, intervals)

    # BEGIN timetabling_solve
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
    # END timetabling_solve
    return solver, starts, slot_of


if __name__ == "__main__":
    solve()
