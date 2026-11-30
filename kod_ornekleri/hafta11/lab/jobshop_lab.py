"""Lab starter: a small 3-job, 2-machine job-shop instance (not ft06/ft10)
-- each job's operations given as (machine, duration) pairs in
processing order. Job 0: (M0, 3), (M1, 2). Job 1: (M0, 2), (M1, 4).
Job 2: (M1, 3), (M0, 1). Every interval variable, every per-job
precedence link, and machine 1's AddNoOverlap call are already wired up
below; machine 0's AddNoOverlap call is missing. Run the script exactly
as given first (it will report a status and a makespan, with no error),
inspect the printed per-operation schedule for machine 0 by hand, then
add the missing call where the TODO says to and re-run.
"""

from ortools.sat.python import cp_model

JOBS = [
    [(0, 3), (1, 2)],
    [(0, 2), (1, 4)],
    [(1, 3), (0, 1)],
]


def build_lab_job_shop(jobs, horizon):
    model = cp_model.CpModel()
    num_machines = 2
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

    for ops in job_intervals:
        for k in range(len(ops) - 1):
            model.Add(ops[k].EndExpr() <= ops[k + 1].StartExpr())

    # BEGIN jobshop_lab_todo
    # TODO: add the missing machine 0 AddNoOverlap call here, the same
    # way machine 1's call is already written below:
    model.AddNoOverlap(machine_intervals[1])
    # END jobshop_lab_todo

    return model, job_intervals, machine_intervals


def solve():
    horizon = sum(duration for job in JOBS for _machine, duration in job)
    model, job_intervals, machine_intervals = build_lab_job_shop(JOBS, horizon)

    makespan = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan, [ops[-1].EndExpr() for ops in job_intervals])
    model.Minimize(makespan)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 42
    status = solver.Solve(model)
    print(f"Status: {solver.StatusName(status)}")
    for job_id, ops in enumerate(job_intervals):
        for op_id, interval in enumerate(ops):
            machine, _duration = JOBS[job_id][op_id]
            start = solver.Value(interval.StartExpr())
            end = solver.Value(interval.EndExpr())
            print(f"job{job_id}_op{op_id}: machine={machine} start={start} end={end}")
    print(f"Makespan: {solver.Value(makespan)}")
    return solver, status, job_intervals, solver.Value(makespan)


if __name__ == "__main__":
    solve()
