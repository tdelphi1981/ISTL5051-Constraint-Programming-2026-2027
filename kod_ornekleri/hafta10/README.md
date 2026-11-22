# Week 10 — Duality, Shadow Prices and What-If Analysis

`gurobipy` code examples for Week 10 (`brifler/hafta10-brif.md`). This week
reopens Week 7's LP/MIP toolbox and asks what a solved model's dual values,
reduced costs and ranging intervals mean, then extends the same models with
parametric sweeps and multi-scenario what-if analysis. No CP-SAT, no
MiniZinc this week.

## Files

```
hafta10/
├── requirements.txt        pinned versions for this course (unchanged since Week 1/7)
├── modeller/
│   ├── diet.py                  Unit 1's grain/dairy diet LP; Pi/RC read-back
│   ├── resource_allocation.py   Unit 2's two-activity LP; sensitivity, sweep, scenarios
│   ├── production_planning.py   Week 7's exact MIP, reused unmodified; scenarios,
│   │                            direct .Pi attempt, model.fixed() sensitivity
│   └── degenerate_lp.py         Unit 4's purpose-built degenerate LP
├── ciktilar/                 real, captured solver output (never fabricated)
│   ├── diet-solution.txt
│   ├── diet-sensitivity.txt
│   ├── resource-allocation-sensitivity.txt
│   ├── resource-allocation-parametric-sweep.csv
│   ├── resource-allocation-scenarios.txt
│   ├── production-planning-scenarios.txt
│   ├── production-planning-mip-sensitivity-attempt.txt
│   └── degenerate-lp-sensitivity.txt
├── lab/
│   ├── sensitivity_report_lab.py           H5 capstone starter (a fifth, distinct LP)
│   └── sensitivity-report-lab-starter-output.txt  real captured run of the starter as given
└── tests/
    └── test_models.py           pytest gate for the week
```

## Gurobi licence

Same rule as Week 7: no `~/gurobi.lic` is present (renamed to
`~/gurobi.lic.expired-2026-01-08`), so every model here runs on pip's
built-in restricted licence (at most 2000 variables/constraints, valid
until 2026-11-23). No file in this week sets `GRB_LICENSE_FILE` or any
other Gurobi environment variable; every model stays at single- or
low-double-digit variable/constraint counts. The "Restricted license"
banner is expected, real output, captured verbatim in every file under
`ciktilar/`.

## Running

From this directory, using the course's shared virtual environment
(`kod_ornekleri/.venv`):

```bash
../.venv/bin/python -m pytest -q

../.venv/bin/python modeller/diet.py
../.venv/bin/python modeller/resource_allocation.py
../.venv/bin/python modeller/production_planning.py
../.venv/bin/python modeller/degenerate_lp.py
../.venv/bin/python lab/sensitivity_report_lab.py
```

To regenerate the captured outputs in `ciktilar/`:

```bash
PYTHONPATH=modeller ../.venv/bin/python -c "import diet; diet.solve()" \
    > ciktilar/diet-solution.txt
PYTHONPATH=modeller ../.venv/bin/python -c "import diet; diet.sensitivity()" \
    > ciktilar/diet-sensitivity.txt
PYTHONPATH=modeller ../.venv/bin/python -c "
import resource_allocation as ra
ra.solve()
ra.sensitivity()" > ciktilar/resource-allocation-sensitivity.txt
PYTHONPATH=modeller ../.venv/bin/python -c "
import resource_allocation as ra
budgets = [round(i * 0.5, 1) for i in range(0, 81)]
ra.write_parametric_sweep_csv(
    'ciktilar/resource-allocation-parametric-sweep.csv', budgets)"
PYTHONPATH=modeller ../.venv/bin/python -c "
import production_planning as pp
pp.scenario_solve()" > ciktilar/production-planning-scenarios.txt
PYTHONPATH=modeller ../.venv/bin/python -c "
import production_planning as pp
pp.mip_sensitivity_attempt()
pp.fixed_model_sensitivity()" \
    > ciktilar/production-planning-mip-sensitivity-attempt.txt
PYTHONPATH=modeller ../.venv/bin/python -c "
import degenerate_lp as dl
dl.solve()
dl.sensitivity()" > ciktilar/degenerate-lp-sensitivity.txt
PYTHONPATH=modeller ../.venv/bin/python -c "
import resource_allocation as ra
ra.scenario_solve()" > ciktilar/resource-allocation-scenarios.txt
../.venv/bin/python lab/sensitivity_report_lab.py \
    > lab/sensitivity-report-lab-starter-output.txt
```

## Notes

- `diet.py`'s optimum matches Unit 1's hand derivation exactly: cost 13.0
  at `grain=2, dairy=3`, `Pi` values `1.4` (protein) and `0.2` (vitamin).
- `resource_allocation.py`'s optimum matches Unit 2's hand derivation
  exactly: objective 20.2 at `h1=1.8, h2=2.8`, `Pi` values `1.1`
  (computing-hours) and `0.7` (staff-hours), computing-hours `SARHS`
  interval `[5.0, 30.0]`, staff-hours `[4.0, 24.0]`. `SAObjLow`/`SAObjUp`
  are read only from `resource-allocation-sensitivity.txt`, never
  hand-derived. The parametric-sweep CSV reproduces the three-segment
  piecewise-linear curve by direct re-solve: slope 2.5 below `C=5`, flat
  slope 1.1 (objective `7 + 1.1C`) on `[5, 30]`, flat at 40 above `C=30`.
- `production_planning.py` reuses Week 7's exact MIP unchanged; its
  3-scenario multi-scenario pass reports baseline `620.0` (an exact
  regression match to Week 7), Scenario 1 (labour budget +20%, to 72)
  `660.0`, Scenario 2 (machine budget +20%, to 48) `720.0` — neither new
  scenario value is hand-derived anywhere upstream, both read only from
  `production-planning-scenarios.txt`.
- `production_planning.py`'s MIP sensitivity attempt: reading `.Pi`
  directly on a solved MIP's constraint raises `AttributeError: Unable to
  retrieve attribute 'Pi'`; the `model.fixed()` workaround optimizes
  successfully but reports `Pi = 0.0` on both constraints, because fixing
  every integer variable to its optimal value removes all remaining
  freedom from the LP (Gurobi's presolve eliminates every row and column) —
  a fixed-model shadow price is not always informative, exactly the
  caveat Unit 4 teaches. Both behaviours are captured verbatim in
  `production-planning-mip-sensitivity-attempt.txt`.
- `degenerate_lp.py`'s optimum matches Unit 4's hand derivation exactly:
  objective 18.0 at `(x1, x2) = (0, 2)`. Its two constraints' `SARHS`
  intervals are `[8.0, inf]` (`c1`, `Pi = 0.0`) and `[0.0, 4.0]`
  (`c2`, `Pi = 4.5`) — each interval touches the constraint's current
  right-hand side on exactly one side (a zero-width "nearest-boundary
  distance"), the real, solver-reported signature of this vertex's
  degeneracy.
- `resource_allocation.py`'s multi-scenario pass reports baseline
  (Scenario 0) `20.2` (an exact match to the plain sensitivity run above),
  Scenario 1 (computing-hours budget +20%, to 14.4) `22.84`, Scenario 2
  (staff-hours budget +20%, to 12) `21.6` — captured verbatim in
  `resource-allocation-scenarios.txt`.
- All four problems (diet, resource allocation, production planning,
  degenerate LP) and a fifth, lab-only LP feed Week 10's sensitivity-report
  checklist (Unit 4, H5); the lab's fifth LP is deliberately distinct from
  every instance above. Its already-complete `solve_and_read_sensitivity()`
  pass reports objective `38.0` at `study_a=3.0, study_b=4.0`, with both
  `library` and `room` binding (`Pi` `2.6` and `0.8`) and both variables at
  zero reduced cost — captured verbatim, as given (before the report
  `TODO` is filled in), in
  `lab/sensitivity-report-lab-starter-output.txt`.
