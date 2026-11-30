"""Lab starter: a fresh three-task, one-resource scheduling instance (not
the chapter's own toy) -- capacity 5; U1 (duration 4, demand 4), U2
(duration 3, demand 3), U3 (duration 1, demand 2), with U1.end <= U3.start.
The interval variables and the precedence constraint are already wired
up below; only the AddCumulative call inside add_cumulative_lab is
missing. Fill it in where the TODO says to, then re-run this script and
check the printed makespan against the value you hand-derived for this
same instance earlier in the lab sheet.
"""

from ortools.sat.python import cp_model

TASKS = ["U1", "U2", "U3"]
DURATIONS = {"U1": 4, "U2": 3, "U3": 1}
DEMANDS = {"U1": 4, "U2": 3, "U3": 2}
CAPACITY = 5
HORIZON = sum(DURATIONS.values())


def build_lab_tasks(model: cp_model.CpModel):
    starts = {}
    intervals = {}
    for task in TASKS:
        duration = DURATIONS[task]
        start = model.NewIntVar(0, HORIZON, f"start_{task}")
        end = model.NewIntVar(0, HORIZON, f"end_{task}")
        interval = model.NewIntervalVar(start, duration, end, f"interval_{task}")
        starts[task] = start
        intervals[task] = interval
    return starts, intervals


def add_lab_precedence(model: cp_model.CpModel, intervals) -> None:
    model.Add(intervals["U1"].EndExpr() <= intervals["U3"].StartExpr())


# BEGIN cumulative_lab_todo
def add_cumulative_lab(model: cp_model.CpModel, intervals) -> None:
    # TODO: add the missing AddCumulative call here -- one interval per
    # task (same order as TASKS), the matching DEMANDS, and CAPACITY.
    pass
# END cumulative_lab_todo


def solve():
    model = cp_model.CpModel()
    starts, intervals = build_lab_tasks(model)
    add_lab_precedence(model, intervals)
    add_cumulative_lab(model, intervals)

    makespan = model.NewIntVar(0, HORIZON, "makespan")
    model.AddMaxEquality(makespan, [intervals[task].EndExpr() for task in TASKS])
    model.Minimize(makespan)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 42
    status = solver.Solve(model)
    print(f"Status: {solver.StatusName(status)}")
    for task in TASKS:
        print(f"{task}: start={solver.Value(starts[task])} end={solver.Value(intervals[task].EndExpr())}")
    print(f"Makespan: {solver.Value(makespan)}")
    return solver, starts, intervals, solver.Value(makespan)


if __name__ == "__main__":
    solve()
