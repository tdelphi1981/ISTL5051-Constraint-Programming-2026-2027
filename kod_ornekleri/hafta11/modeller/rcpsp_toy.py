"""This brief's ten-activity resource-constrained project scheduling
(RCPSP) toy instance: one renewable resource, capacity 4; ten activities
including two zero-duration dummy Start/End activities marking the
project's single entry and exit point. Both the dummy activities and the
eight real activities are modelled as interval variables of the same
kind (Start/End simply carry duration 0), so `build_rcpsp_intervals` needs
no special case; only `add_rcpsp_cumulative` filters the dummies out,
since they place zero demand on the shared resource. No optimal makespan
is hand-derived in the brief; the exact value comes from this real run.
"""

from ortools.sat.python import cp_model

# BEGIN rcpsp_instance
RCPSP_ACTIVITIES = [
    {"id": 0, "name": "Start", "duration": 0, "demand": 0, "predecessors": []},
    {"id": 1, "name": "A", "duration": 4, "demand": 2, "predecessors": [0]},
    {"id": 2, "name": "B", "duration": 3, "demand": 3, "predecessors": [0]},
    {"id": 3, "name": "C", "duration": 2, "demand": 2, "predecessors": [0]},
    {"id": 4, "name": "D", "duration": 5, "demand": 1, "predecessors": [1, 2]},
    {"id": 5, "name": "E", "duration": 3, "demand": 2, "predecessors": [2, 3]},
    {"id": 6, "name": "F", "duration": 4, "demand": 3, "predecessors": [3]},
    {"id": 7, "name": "G", "duration": 2, "demand": 2, "predecessors": [4, 5]},
    {"id": 8, "name": "H", "duration": 3, "demand": 1, "predecessors": [5, 6]},
    {"id": 9, "name": "End", "duration": 0, "demand": 0, "predecessors": [7, 8]},
]
RESOURCE_CAPACITY = 4
# END rcpsp_instance


def build_rcpsp_intervals(model: cp_model.CpModel, horizon: int):
    # BEGIN rcpsp_intervals
    starts = {}
    intervals = {}
    for activity in RCPSP_ACTIVITIES:
        aid, duration = activity["id"], activity["duration"]
        start = model.NewIntVar(0, horizon, f"start_{aid}")
        end = model.NewIntVar(0, horizon, f"end_{aid}")
        interval = model.NewIntervalVar(start, duration, end, f"interval_{aid}")
        starts[aid] = start
        intervals[aid] = interval
    return starts, intervals
    # END rcpsp_intervals


def add_rcpsp_precedence(model: cp_model.CpModel, intervals) -> None:
    # BEGIN rcpsp_precedence
    for activity in RCPSP_ACTIVITIES:
        for pred_id in activity["predecessors"]:
            model.Add(intervals[pred_id].EndExpr() <= intervals[activity["id"]].StartExpr())
    # END rcpsp_precedence


def add_rcpsp_cumulative(model: cp_model.CpModel, intervals) -> None:
    # BEGIN rcpsp_cumulative
    real_activities = [a for a in RCPSP_ACTIVITIES if a["duration"] > 0]
    real_intervals = [intervals[a["id"]] for a in real_activities]
    demands = [a["demand"] for a in real_activities]
    model.AddCumulative(real_intervals, demands, RESOURCE_CAPACITY)
    # END rcpsp_cumulative


def solve():
    horizon = sum(a["duration"] for a in RCPSP_ACTIVITIES)
    model = cp_model.CpModel()
    starts, intervals = build_rcpsp_intervals(model, horizon)
    add_rcpsp_precedence(model, intervals)
    add_rcpsp_cumulative(model, intervals)

    # BEGIN rcpsp_makespan_solve
    makespan = intervals[9].EndExpr()
    model.Minimize(makespan)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 42
    status = solver.Solve(model)
    print(f"Status: {solver.StatusName(status)}")
    for activity in RCPSP_ACTIVITIES:
        aid = activity["id"]
        end_value = solver.Value(intervals[aid].EndExpr())
        print(f"{activity['name']}: start={solver.Value(starts[aid])} end={end_value}")
    print(f"Makespan: {solver.Value(makespan)}")
    # END rcpsp_makespan_solve

    export_schedule(solver, starts, intervals, "ciktilar/rcpsp-toy-schedule.csv")
    return solver, status, starts, intervals, solver.Value(makespan)


def export_schedule(solver, starts, intervals, path):
    # BEGIN rcpsp_export_schedule
    with open(path, "w") as f:
        f.write("activity,start,end,demand\n")
        for activity in RCPSP_ACTIVITIES:
            aid = activity["id"]
            start = solver.Value(starts[aid])
            end = solver.Value(intervals[aid].EndExpr())
            f.write(f"{activity['name']},{start},{end},{activity['demand']}\n")
    # END rcpsp_export_schedule


if __name__ == "__main__":
    solve()
