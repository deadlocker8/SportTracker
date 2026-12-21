from datetime import date, datetime

from sporttracker.absence.AbsenceEntity import Absence
from sporttracker.absence.AbsenceMonthEntry import AbsenceMonthEntry
from sporttracker.absence.AbsenceType import AbsenceType


def create_entry(startDate: date, endDate: date, startDateInMonth: date, endDateInMonth: date) -> AbsenceMonthEntry:
    absence = Absence(type=AbsenceType.VACATION, start_date=startDate, end_date=endDate)
    return AbsenceMonthEntry(absence=absence, start_date_in_month=startDateInMonth, end_date_in_month=endDateInMonth)


class TestAbsenceMonthEntry:
    def test_absence_within_month(self) -> None:
        entry = create_entry(date(2026, 3, 2), date(2026, 3, 4), date(2026, 3, 2), date(2026, 3, 4))

        assert entry.get_number_of_days_in_month() == 3

    def test_absence_continues_in_next_month(self) -> None:
        entry = create_entry(date(2026, 7, 28), date(2026, 8, 10), date(2026, 7, 28), date(2026, 7, 31))

        assert entry.get_number_of_days_in_month() == 4

    def test_absence_continues_from_previous_month(self) -> None:
        entry = create_entry(date(2026, 7, 28), date(2026, 8, 10), date(2026, 8, 1), date(2026, 8, 10))

        assert entry.get_number_of_days_in_month() == 10

    def test_absence_spans_whole_month(self) -> None:
        entry = create_entry(date(2026, 1, 20), date(2026, 3, 5), date(2026, 2, 1), date(2026, 2, 28))

        assert entry.get_number_of_days_in_month() == 28

    def test_sorted_above_workouts_on_last_absence_day(self) -> None:
        entry = create_entry(date(2026, 3, 2), date(2026, 3, 4), date(2026, 3, 2), date(2026, 3, 4))

        assert entry.get_date_time() > datetime(2026, 3, 4, 23, 59)
        assert entry.get_date_time() < datetime(2026, 3, 5, 0, 0)
