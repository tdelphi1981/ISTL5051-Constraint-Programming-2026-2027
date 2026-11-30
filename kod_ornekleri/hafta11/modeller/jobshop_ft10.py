"""Classical Fisher & Thompson (1963) ft10 job-shop benchmark: 10 jobs, 10
machines, each job's operations given as (machine, duration) pairs in
processing order. Published optimal makespan is 930 (Applegate & Cook,
1991); a 60-second CP-SAT time limit is not guaranteed to prove that
optimum, so this module reports whatever the real run's status and
objective actually are (`kod_ornekleri/hafta11/ciktilar/jobshop-ft10-solution.txt`),
never an assumed OPTIMAL/930. Reuses `jobshop_ft06.build_job_shop_model`
since the two instances share the exact same generic job-shop CP-SAT
model.
"""

from ortools.sat.python import cp_model

from jobshop_ft06 import build_job_shop_model

# BEGIN ft10_instance
FT10_JOBS = [
    [(0, 29), (1, 78), (2, 9), (3, 36), (4, 49), (5, 11), (6, 62), (7, 56), (8, 44), (9, 21)],
    [(0, 43), (2, 90), (4, 75), (9, 11), (3, 69), (1, 28), (6, 46), (5, 46), (7, 72), (8, 30)],
    [(1, 91), (0, 85), (3, 39), (2, 74), (8, 90), (5, 10), (7, 12), (6, 89), (9, 45), (4, 33)],
    [(1, 81), (2, 95), (0, 71), (4, 99), (6, 9), (8, 52), (7, 85), (3, 98), (9, 22), (5, 43)],
    [(2, 14), (0, 6), (1, 22), (5, 61), (3, 26), (4, 69), (8, 21), (7, 49), (9, 72), (6, 53)],
    [(2, 84), (1, 2), (5, 52), (3, 95), (8, 48), (9, 72), (0, 47), (6, 65), (4, 6), (7, 25)],
    [(1, 46), (0, 37), (3, 61), (2, 13), (6, 32), (5, 21), (9, 32), (8, 89), (7, 30), (4, 55)],
    [(2, 31), (0, 86), (1, 46), (5, 74), (4, 32), (6, 88), (8, 19), (9, 48), (7, 36), (3, 79)],
    [(0, 76), (1, 69), (3, 76), (5, 51), (2, 85), (9, 11), (6, 40), (7, 89), (4, 26), (8, 74)],
    [(1, 85), (0, 13), (2, 61), (6, 7), (8, 64), (9, 76), (5, 47), (3, 52), (4, 90), (7, 45)],
]
# END ft10_instance


def solve(time_limit_seconds: float = 60.0):
    horizon = sum(duration for job in FT10_JOBS for _machine, duration in job)
    model, job_intervals, _machine_intervals = build_job_shop_model(FT10_JOBS, horizon)
    makespan = model.NewIntVar(0, horizon, "makespan")
    model.AddMaxEquality(makespan, [ops[-1].EndExpr() for ops in job_intervals])
    model.Minimize(makespan)

    # BEGIN ft10_solve
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 42
    solver.parameters.max_time_in_seconds = time_limit_seconds
    status = solver.Solve(model)
    print(f"Status: {solver.StatusName(status)}")
    print(f"Makespan: {solver.Value(makespan)}")
    # END ft10_solve
    return solver, status, solver.Value(makespan)


if __name__ == "__main__":
    solve()
