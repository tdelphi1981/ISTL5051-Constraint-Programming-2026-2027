"""Unit 1's exact three-task, one-resource scheduling toy: one renewable
resource with capacity 4; T1 (duration 3, demand 3), T2 (duration 2,
demand 2), T3 (duration 2, demand 1) with T1.end <= T3.start. Hand-derived
optimal makespan is 5; this model reproduces that value with a real
CP-SAT run.
"""

from ortools.sat.python import cp_model

TASKS = ["T1", "T2", "T3"]
DURATIONS = {"T1": 3, "T2": 2, "T3": 2}
DEMANDS = {"T1": 3, "T2": 2, "T3": 1}
CAPACITY = 4
HORIZON = sum(DURATIONS.values())


def build_toy_tasks(model: cp_model.CpModel):
    # BEGIN toy_intervals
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
    # END toy_intervals


def add_toy_precedence(model: cp_model.CpModel, intervals) -> None:
    # BEGIN toy_precedence
    model.Add(intervals["T1"].EndExpr() <= intervals["T3"].StartExpr())
    # END toy_precedence


def add_toy_cumulative(model: cp_model.CpModel, intervals) -> None:
    # BEGIN toy_cumulative
    ordered = [intervals[task] for task in TASKS]
    demands = [DEMANDS[task] for task in TASKS]
    model.AddCumulative(ordered, demands, CAPACITY)
    # END toy_cumulative


def solve():
    model = cp_model.CpModel()
    starts, intervals = build_toy_tasks(model)
    add_toy_precedence(model, intervals)
    add_toy_cumulative(model, intervals)

    # BEGIN toy_makespan_solve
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
    # END toy_makespan_solve
    return solver, starts, intervals, solver.Value(makespan)


if __name__ == "__main__":
    solve()
