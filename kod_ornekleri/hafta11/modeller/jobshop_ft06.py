"""Classical Fisher & Thompson (1963) ft06 job-shop benchmark: 6 jobs, 6
machines, each job's operations given as (machine, duration) pairs in
processing order. Published optimal makespan is 55; the pytest gate checks
the real CP-SAT run reproduces it exactly, a transcription safety net for
this 36-entry table. `build_job_shop_model` is generic (reused by
`jobshop_ft10.py` for the larger 10x10 instance).
"""

from ortools.sat.python import cp_model

# BEGIN ft06_instance
FT06_JOBS = [
    [(2, 1), (0, 3), (1, 6), (3, 7), (5, 3), (4, 6)],
    [(1, 8), (2, 5), (4, 10), (5, 10), (0, 10), (3, 4)],
    [(2, 5), (3, 4), (5, 8), (0, 9), (1, 1), (4, 7)],
    [(1, 5), (0, 5), (2, 5), (3, 3), (4, 8), (5, 9)],
    [(2, 9), (1, 3), (4, 5), (5, 4), (0, 3), (3, 1)],
    [(1, 3), (3, 3), (5, 9), (0, 10), (4, 4), (2, 1)],
]
# END ft06_instance


def build_job_shop_model(jobs, horizon):
    model = cp_model.CpModel()
    num_machines = len(jobs)
    # BEGIN ft06_intervals
    job_intervals = []
    machine_intervals = {m: [] for m in range(num_machines)}
    for job_id, operations in enumerate(jobs):
        ops = []
        for op_id, (machine, duration) in enumerate(operations):
            suffix = f"{job_id}_{op_id}"
            start = model.NewIntVar(0, horizon, f"start_{suffix}")
            end = model.NewIntVar(0, horizon, f"end_{suffix}")
            interval = model.NewIntervalVar(start, duration, end, f"interval_{suffix}")
            ops.append(interval)
            machine_intervals[machine].append(interval)
        job_intervals.append(ops)
    # END ft06_intervals

    # BEGIN ft06_constraints
    for ops in job_intervals:
        for k in range(len(ops) - 1):
            model.Add(ops[k].EndExpr() <= ops[k + 1].StartExpr())
    for machine_ops in machine_intervals.values():
        model.AddNoOverlap(machine_ops)
    # END ft06_constraints
    return model, job_intervals, machine_intervals


def solve():
    horizon = sum(duration for job in FT06_JOBS for _machine, duration in job)
    model, job_intervals, _machine_intervals = build_job_shop_model(FT06_JOBS, horizon)

    # BEGIN ft06_objective_solve
    makespan = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan, [ops[-1].EndExpr() for ops in job_intervals])
    model.Minimize(makespan)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 42
    status = solver.Solve(model)
    print(f"Status: {solver.StatusName(status)}")
    print(f"Makespan: {solver.Value(makespan)}")
    # END ft06_objective_solve

    export_schedule(solver, FT06_JOBS, job_intervals, "ciktilar/jobshop-ft06-schedule.csv")
    return solver, status, job_intervals, solver.Value(makespan)


def export_schedule(solver, jobs, job_intervals, path):
    # BEGIN ft06_export_schedule
    with open(path, "w") as f:
        f.write("job,machine,start,end\n")
        for job_id, operations in enumerate(jobs):
            for op_id, (machine, _duration) in enumerate(operations):
                interval = job_intervals[job_id][op_id]
                start = solver.Value(interval.StartExpr())
                end = solver.Value(interval.EndExpr())
                f.write(f"{job_id},{machine},{start},{end}\n")
    # END ft06_export_schedule


if __name__ == "__main__":
    solve()
