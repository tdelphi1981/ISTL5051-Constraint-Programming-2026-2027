# Week 11 — Constraint-Based Scheduling I

CP-SAT scheduling code examples for Week 11 (`brifler/hafta11-brif.md`).
This week is CP-SAT scheduling API only (`NewIntervalVar`, `AddNoOverlap`,
`AddCumulative`); no Gurobi, no MiniZinc.

## Files

```
hafta11/
├── requirements.txt        pinned versions for this course (ortools, minizinc,
│                            pytest, gurobipy) — see ders-profili.md kod_dili
├── modeller/
│   ├── toy_scheduling.py    Unit 1's exact 3-task, 1-resource toy (capacity 4)
│   ├── jobshop_ft06.py      Fisher & Thompson 6x6 job-shop benchmark (optimum 55)
│   ├── jobshop_ft10.py      Fisher & Thompson 10x10 job-shop benchmark, 60s limit
│   └── rcpsp_toy.py         10-activity resource-constrained project schedule
├── ciktilar/                real, captured solver output (never fabricated)
│   ├── toy-scheduling-solution.txt
│   ├── jobshop-ft06-solution.txt
│   ├── jobshop-ft06-schedule.csv
│   ├── jobshop-ft10-solution.txt
│   ├── rcpsp-toy-solution.txt
│   └── rcpsp-toy-schedule.csv
└── tests/
    └── test_scheduling.py   pytest gate for the week
```

## Running

From this directory, using the course's shared virtual environment
(`kod_ornekleri/.venv`):

```bash
# run pytest gate
../.venv/bin/python -m pytest -q

# run a single model directly (prints to stdout)
../.venv/bin/python modeller/toy_scheduling.py
../.venv/bin/python modeller/jobshop_ft06.py
../.venv/bin/python modeller/jobshop_ft10.py
../.venv/bin/python modeller/rcpsp_toy.py
```

To regenerate the captured outputs in `ciktilar/`:

```bash
../.venv/bin/python modeller/toy_scheduling.py > ciktilar/toy-scheduling-solution.txt
../.venv/bin/python modeller/jobshop_ft06.py > ciktilar/jobshop-ft06-solution.txt
../.venv/bin/python modeller/jobshop_ft10.py > ciktilar/jobshop-ft10-solution.txt
../.venv/bin/python modeller/rcpsp_toy.py > ciktilar/rcpsp-toy-solution.txt
```

`jobshop_ft06.py` and `rcpsp_toy.py` also write
`ciktilar/jobshop-ft06-schedule.csv` and `ciktilar/rcpsp-toy-schedule.csv`
as a side effect of `solve()`, the Gantt figures' sole data source.

All models use `solver.parameters.num_workers = 1` and a fixed
`random_seed`, so CP-SAT's search order — and therefore the exact
solution printed — is deterministic across runs.

## Model notes

- `toy_scheduling.py` is Unit 1's exact hand-worked three-task instance
  (capacity 4; `T1` duration 3 demand 3; `T2` duration 2 demand 2; `T3`
  duration 2 demand 1, `T1.end <= T3.start`), reproducing the unit's
  hand-derived makespan of 5 with a real solver run.
- `jobshop_ft06.py` hardcodes the classical Fisher & Thompson (1963) 6x6
  instance and exposes a generic `build_job_shop_model(jobs, horizon)`
  helper (per-job precedence chain plus one `AddNoOverlap` call per
  machine); the real run proves `OPTIMAL` at makespan 55, matching the
  published literature value exactly — the pytest gate is the
  transcription safety net for the 36-entry table.
- `jobshop_ft10.py` hardcodes the classical 10x10 instance and imports
  `build_job_shop_model` from `jobshop_ft06.py` (identical generic
  job-shop model, larger instance). Solved with a 60-second CP-SAT time
  limit; the real run proves `OPTIMAL` at makespan 930 in about 22
  seconds, matching the published optimum (Applegate & Cook, 1991) — the
  time limit is not exhausted this run, but the code and the ders notu
  report whatever the real captured status says, never an assumed value.
- `rcpsp_toy.py` models this brief's ten-activity RCPSP instance (one
  renewable resource, capacity 4), modelling the dummy Start/End
  activities as zero-duration interval variables like every other
  activity (`build_rcpsp_intervals` needs no special case; only
  `add_rcpsp_cumulative` filters the zero-duration dummies out, since
  they place no demand on the resource). The real run proves `OPTIMAL`
  at makespan 15; no optimal value is hand-derived in the brief, so this
  captured run is the sole source of truth for that number.

## Notes

- These four models are the week's entire new API surface
  (`NewIntervalVar`, `AddNoOverlap`, `AddCumulative`); no optional
  interval variables, timetabling, rostering or CP-MIP hybrids appear
  here — all of those are Week 12's job, which reuses this week's
  per-machine `NoOverlap` grouping (job-shop) and single-resource
  `AddCumulative` pattern (RCPSP) for room/time/staff assignment.
- `jobshop_ft06.py`/`jobshop_ft10.py` and `rcpsp_toy.py` are this
  semester's only appearance of job-shop/flow-shop scheduling and RCPSP
  in the problem pool; their mechanics carry forward into Week 12's
  timetabling and rostering models, not the instances themselves.
