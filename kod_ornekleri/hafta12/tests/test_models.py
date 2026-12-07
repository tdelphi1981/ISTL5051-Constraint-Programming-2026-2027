"""Pytest gate for Week 12: the timetabling model's solution respects
every conflict pair and the room-capacity resource; the nurse-rostering-
week model's schedule satisfies hard coverage, one-shift-per-day and the
new rest rule, with penalty bookkeeping recomputed independently; the
LBBD demo's iteration-1 proposal is the hand-proven forced group, exactly
one cut is added, and the loop converges within the bounded round count.
Only the LBBD test needs gurobipy, guarded with importorskip.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "modeller"))

import course_exam_timetabling  # noqa: E402
import nurse_rostering_week  # noqa: E402


def test_timetabling_conflicts_and_room_capacity_are_respected() -> None:
    solver, _starts, slot_of = course_exam_timetabling.solve()
    assert solver.StatusName() in ("OPTIMAL", "FEASIBLE")
    for course_a, course_b in course_exam_timetabling.CONFLICTS:
        assert slot_of[course_a] != slot_of[course_b]
    for slot in range(course_exam_timetabling.NUM_SLOTS):
        count = sum(1 for c in course_exam_timetabling.COURSES if slot_of[c] == slot)
        assert count <= course_exam_timetabling.ROOM_CAPACITY


def test_rostering_hard_constraints_and_rest_rule_hold() -> None:
    solver, shift, total_penalty = nurse_rostering_week.solve()
    for day in nurse_rostering_week.DAYS:
        for shift_type in nurse_rostering_week.SHIFT_TYPES:
            covering = sum(
                solver.Value(shift[nurse, day, shift_type])
                for nurse in nurse_rostering_week.NURSES
            )
            assert covering == 1
    for nurse in nurse_rostering_week.NURSES:
        for day in nurse_rostering_week.DAYS:
            worked = sum(
                solver.Value(shift[nurse, day, shift_type])
                for shift_type in nurse_rostering_week.SHIFT_TYPES
            )
            assert worked <= 1
    for nurse in nurse_rostering_week.NURSES:
        for day_index in range(len(nurse_rostering_week.DAYS) - 1):
            today = nurse_rostering_week.DAYS[day_index]
            tomorrow = nurse_rostering_week.DAYS[day_index + 1]
            evening_today = solver.Value(shift[nurse, today, "evening"])
            morning_tomorrow = solver.Value(shift[nurse, tomorrow, "morning"])
            assert not (evening_today and morning_tomorrow)

    actual_penalty = sum(
        nurse_rostering_week.PREFERENCE_WEIGHTS[nurse]
        * solver.Value(shift[nurse, day, "evening"])
        for nurse in nurse_rostering_week.NURSES
        for day in nurse_rostering_week.DAYS
    )
    assert total_penalty == actual_penalty
    assert isinstance(total_penalty, int)


def test_lbbd_forced_iteration_one_group_one_cut_and_convergence() -> None:
    pytest.importorskip("gurobipy")
    import lbbd_timetable_demo  # noqa: E402

    rounds = lbbd_timetable_demo.run_lbbd()

    assert rounds[0]["objective"] == pytest.approx(4.0)
    assert sorted(rounds[0]["offending"]) == ["C2", "C4", "C6"]

    cuts_added = sum(1 for r in rounds if r["offending"] is not None)
    assert cuts_added == 1

    assert len(rounds) <= lbbd_timetable_demo.MAX_ROUNDS
    final = rounds[-1]
    assert final["offending"] is None
    final_slot_of = final["slot_of"]
    for slot in range(lbbd_timetable_demo.NUM_SLOTS):
        count = sum(
            1 for c in lbbd_timetable_demo.COURSES if final_slot_of[c] == slot
        )
        assert count <= lbbd_timetable_demo.ROOM_CAPACITY
