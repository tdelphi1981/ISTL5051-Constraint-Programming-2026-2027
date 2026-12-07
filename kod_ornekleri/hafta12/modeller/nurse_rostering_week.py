"""Direct extension of Week 8's exact nurse-preference instance
(kod_ornekleri/hafta08/modeller/nurse_preferences.py): the same three
nurses N1-N3 and the same weighted "avoid evenings" preference
(PREFERENCE_WEIGHTS unchanged), now run over a full five-day working week
(Mon-Fri) instead of two days. One genuinely new hard constraint is added:
a nurse who works the evening shift on day d may not work the morning
shift on day d + 1.
"""

from ortools.sat.python import cp_model

NURSES = ["N1", "N2", "N3"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
SHIFT_TYPES = ["morning", "evening"]
PREFERENCE_WEIGHTS = {"N1": 3, "N2": 2, "N3": 1}


def build_shift_vars(model: cp_model.CpModel) -> dict[tuple[str, str, str], cp_model.IntVar]:
    # BEGIN rostering_shift_vars
    return {
        (nurse, day, shift): model.NewBoolVar(f"shift_{nurse}_{day}_{shift}")
        for nurse in NURSES
        for day in DAYS
        for shift in SHIFT_TYPES
    }
    # END rostering_shift_vars


def add_hard_constraints(
    model: cp_model.CpModel, shift: dict[tuple[str, str, str], cp_model.IntVar]
) -> None:
    # BEGIN rostering_hard_constraints
    for day in DAYS:
        for shift_type in SHIFT_TYPES:
            model.Add(sum(shift[nurse, day, shift_type] for nurse in NURSES) == 1)
    for nurse in NURSES:
        for day in DAYS:
            model.Add(sum(shift[nurse, day, shift_type] for shift_type in SHIFT_TYPES) <= 1)
    # END rostering_hard_constraints


def add_rest_constraint(
    model: cp_model.CpModel, shift: dict[tuple[str, str, str], cp_model.IntVar]
) -> None:
    # BEGIN rostering_rest_constraint
    for nurse in NURSES:
        for day_index in range(len(DAYS) - 1):
            today, tomorrow = DAYS[day_index], DAYS[day_index + 1]
            model.AddImplication(
                shift[nurse, today, "evening"], shift[nurse, tomorrow, "morning"].Not()
            )
    # END rostering_rest_constraint


def add_preference_vars(
    model: cp_model.CpModel, shift: dict[tuple[str, str, str], cp_model.IntVar]
) -> dict[tuple[str, str], cp_model.IntVar]:
    # BEGIN rostering_preference_vars
    pref_violated = {}
    for nurse in NURSES:
        for day in DAYS:
            violated = model.NewBoolVar(f"pref_violated_{nurse}_{day}")
            model.Add(shift[nurse, day, "evening"] == 1).OnlyEnforceIf(violated)
            model.Add(shift[nurse, day, "evening"] == 0).OnlyEnforceIf(violated.Not())
            pref_violated[(nurse, day)] = violated
    return pref_violated
    # END rostering_preference_vars


def add_objective(
    model: cp_model.CpModel, pref_violated: dict[tuple[str, str], cp_model.IntVar]
) -> cp_model.LinearExpr:
    # BEGIN rostering_objective
    total_penalty = sum(
        PREFERENCE_WEIGHTS[nurse] * violated for (nurse, _day), violated in pref_violated.items()
    )
    model.Minimize(total_penalty)
    return total_penalty
    # END rostering_objective


def solve():
    model = cp_model.CpModel()
    shift = build_shift_vars(model)
    add_hard_constraints(model, shift)
    add_rest_constraint(model, shift)
    pref_violated = add_preference_vars(model, shift)
    total_penalty = add_objective(model, pref_violated)

    # BEGIN rostering_solve
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 42
    status = solver.Solve(model)
    print(f"Status: {solver.StatusName(status)}")
    for nurse in NURSES:
        row = []
        for day in DAYS:
            worked = [s for s in SHIFT_TYPES if solver.Value(shift[nurse, day, s])]
            row.append(f"{day}:{worked[0] if worked else 'off'}")
        print(f"{nurse}: {'  '.join(row)}")
    print(f"Total penalty: {solver.Value(total_penalty)}")
    # END rostering_solve
    return solver, shift, solver.Value(total_penalty)


if __name__ == "__main__":
    solve()
