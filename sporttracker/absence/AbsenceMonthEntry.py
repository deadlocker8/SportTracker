import calendar
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from sporttracker.absence.AbsenceEntity import Absence, get_absences_by_date_range
from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.helpers.DateTimeAccess import DateTimeAccess


@dataclass
class AbsenceMonthEntry(DateTimeAccess):
    absence: Absence
    start_date_in_month: date
    end_date_in_month: date

    def get_date_time(self) -> datetime:
        return datetime.combine(self.end_date_in_month, time.max)

    def get_number_of_days_in_month(self) -> int:
        return (self.end_date_in_month - self.start_date_in_month).days + 1

    def contains_date(self, day: date) -> bool:
        return self.start_date_in_month <= day <= self.end_date_in_month


def get_absence_entries_by_year_and_month(year: int, month: int) -> list[AbsenceMonthEntry]:
    __, numberOfDays = calendar.monthrange(year, month)
    firstDayOfMonth = date(year=year, month=month, day=1)
    lastDayOfMonth = date(year=year, month=month, day=numberOfDays)

    return [
        AbsenceMonthEntry(
            absence=absence,
            start_date_in_month=max(absence.start_date, firstDayOfMonth),
            end_date_in_month=min(absence.end_date, lastDayOfMonth),
        )
        for absence in get_absences_by_date_range(firstDayOfMonth, lastDayOfMonth)
    ]


def get_number_of_absence_days_by_year_and_month(year: int, month: int, absenceTypes: list[AbsenceType]) -> int:
    """
    Returns the number of distinct days in the given month that are covered by at least one absence of the given types.
    Overlapping absences are counted only once per day.
    """
    if not absenceTypes:
        return 0

    absenceDays: set[date] = set()
    for entry in get_absence_entries_by_year_and_month(year, month):
        if entry.absence.type not in absenceTypes:
            continue

        for offset in range(entry.get_number_of_days_in_month()):
            absenceDays.add(entry.start_date_in_month + timedelta(days=offset))

    return len(absenceDays)
