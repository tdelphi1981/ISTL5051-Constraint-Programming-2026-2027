# Week 12 — Scheduling and Planning II: Timetabling, Rostering and Hybrids

Code examples for Week 12 (`brifler/hafta12-brif.md`). This week uses
CP-SAT and `gurobipy` **together** for the first time, on the classic
university timetabling / nurse rostering problem family. No MiniZinc.

## Files

```
hafta12/
├── requirements.txt        pinned versions for this course (ortools, minizinc,
│                            pytest, gurobipy) — see ders-profili.md kod_dili
├── modeller/
│   ├── course_exam_timetabling.py   Unit 1: six-course/three-slot/capacity-2-room
│   │                                  timetabling instance, interval variables
│   ├── nurse_rostering_week.py      Unit 2: Week 8's 3-nurse instance scaled to
│   │                                  a full 5-day week, plus a new rest-hour rule
│   └── lbbd_timetable_demo.py       Unit 3: two-iteration logic-based Benders
│                                      demo (gurobipy master + counting subproblem)
│                                      on Unit 1's exact instance
├── ciktilar/                real, captured solver output (never fabricated)
│   ├── course-exam-timetabling-solution.txt
│   ├── nurse-rostering-week-solution.txt
│   └── lbbd-timetable-demo-trace.txt
├── lab/
│   ├── timetabling_lab.py                 seven-course, four-slot variant with the
│   │                                        AddCumulative call missing (TODO)
│   ├── timetabling-lab-starter-output.txt  real output before the fix (capacity
│   │                                        violated: 3 courses in one slot)
│   └── timetabling-lab-solution.txt        real output after the fix
└── tests/
    └── test_models.py       pytest gate for the week (LBBD test guarded by
                               pytest.importorskip("gurobipy"))
```

## Running

From this directory, using the course's shared virtual environment
(`kod_ornekleri/.venv`):

```bash
# run pytest gate
../.venv/bin/python -m pytest -q

# run a single model directly (prints to stdout)
../.venv/bin/python modeller/course_exam_timetabling.py
../.venv/bin/python modeller/nurse_rostering_week.py
../.venv/bin/python modeller/lbbd_timetable_demo.py

# lab starter (missing AddCumulative call)
../.venv/bin/python lab/timetabling_lab.py
```

To regenerate the captured outputs in `ciktilar/`:

```bash
../.venv/bin/python modeller/course_exam_timetabling.py \
    > ciktilar/course-exam-timetabling-solution.txt
../.venv/bin/python modeller/nurse_rostering_week.py \
    > ciktilar/nurse-rostering-week-solution.txt
../.venv/bin/python modeller/lbbd_timetable_demo.py \
    > ciktilar/lbbd-timetable-demo-trace.txt
```

All CP-SAT models use `solver.parameters.num_workers = 1` and a fixed
`random_seed`, so the exact solution printed is deterministic across runs.
No Gurobi environment variable is set anywhere in this week's code; the
LBBD master's 18 binary variables stay far under the restricted pip
licence's 2000-variable/constraint cap, so the same code keeps working
unchanged once the academic licence is renewed.

## Model notes

- `course_exam_timetabling.py` recasts Unit 1's six-course, seven-conflict-
  pair, capacity-2-room instance as an interval-variable scheduling
  problem: seven pairwise `AddNoOverlap` calls for the conflict pairs, one
  `AddCumulative` call for the shared room. The captured run places every
  conflict pair in different slots and fills every slot to exactly
  capacity (2 of 2), matching the brief's hand-verified assignment shape.
- `nurse_rostering_week.py` extends
  `kod_ornekleri/hafta08/modeller/nurse_preferences.py`'s exact 3-nurse,
  weighted-evening-preference model from 2 days to a full 5-day week and
  adds one new hard constraint, `AddImplication`-based rest hours (evening
  on day *d* forbids morning on day *d + 1*). The captured run's total
  penalty is 5 (all five weekday evenings routed to N3, the cheapest
  preference weight) — this total is not hand-derivable in advance (too
  large to enumerate by hand) and is read directly from the real run.
- `lbbd_timetable_demo.py` runs Unit 3's small, hand-traced logic-based
  Benders demo on Unit 1's exact instance: a `gurobipy` master with only
  the seven conflict constraints (no notion of the room's capacity)
  proposes a slot assignment; a counting subproblem checks the capacity-2
  rule the master ignored. Round 1's master is forced, by the conflict
  graph's unique maximum independent set, to place {C2, C4, C6} together
  in the cheapest slot (objective 4) — the subproblem rejects this (3 > 2)
  and the loosest correct cut, `x[C2,s] + x[C4,s] + x[C6,s] <= 2` for
  every slot `s`, is added. Round 2's master re-optimizes to objective 6,
  a 2-2-2 split across the three slots ({C2,C5}, {C3,C6}, {C1,C4} in the
  captured run), which the subproblem accepts — the loop converges in
  exactly 2 rounds with exactly 1 cut, matching the brief's hand-proof of
  the forced objective values (4, then 6) and the always-capacity-feasible
  2-2-2 structure, without claiming which of the tied 2-2-2 splits Gurobi
  returns.

## Notes

- Unit 1's instance is deliberately reused unchanged by Unit 3's LBBD demo
  and is the same instance Week 15's infeasibility chapter later revisits
  in a modified, genuinely infeasible form — nothing in this week's models
  is infeasible.
- `lab/timetabling_lab.py` uses a fresh seven-course, four-slot instance
  (not Unit 1's six-course C1-C6 instance) so the lab cannot be solved by
  copying Unit 1's answer; with the `AddCumulative` call missing, the
  captured starter output places 3 courses in two different slots (over
  capacity 2), and the captured solution output (after adding the missing
  call) respects capacity everywhere.
