import enum
from dataclasses import dataclass

from sporttracker.absence.AbsenceMonthEntry import AbsenceMonthEntry
from sporttracker.maintenance.MaintenanceEventInstanceEntity import MaintenanceEvent
from sporttracker.monthGoal.MonthGoalEntity import MonthGoalSummary
from sporttracker.workout.WorkoutModel import DistanceWorkoutModel, FitnessWorkoutModel

MonthEntry = DistanceWorkoutModel | FitnessWorkoutModel | MaintenanceEvent | AbsenceMonthEntry


class AbsenceBracketPosition(enum.Enum):
    NONE = 'NONE'
    START = 'START'
    INSIDE = 'INSIDE'
    END = 'END'


@dataclass
class MonthListItem:
    entry: MonthEntry
    bracket_position: AbsenceBracketPosition = AbsenceBracketPosition.NONE


@dataclass
class MonthModel:
    name: str
    items: list[MonthListItem]
    goals: list[MonthGoalSummary]


def build_month_list_items(entries: list[MonthEntry]) -> list[MonthListItem]:
    """
    Expects entries sorted newest first. An absence card sorts above every entry of its period
    (see AbsenceMonthEntry.get_date_time), so its period is the run of entries directly below it.
    That run gets a bracket if it contains a workout. If absences overlap, the one ending latest wins.
    """
    items = [MonthListItem(entry) for entry in entries]

    for startIndex, absence in enumerate(entries):
        if not isinstance(absence, AbsenceMonthEntry):
            continue

        endIndex = startIndex
        while endIndex + 1 < len(entries) and absence.contains_date(entries[endIndex + 1].get_date_time().date()):
            endIndex += 1

        span = items[startIndex : endIndex + 1]
        hasWorkout = any(isinstance(item.entry, DistanceWorkoutModel | FitnessWorkoutModel) for item in span)
        isFree = all(item.bracket_position == AbsenceBracketPosition.NONE for item in span)
        if not hasWorkout or not isFree:
            continue

        for item in span:
            item.bracket_position = AbsenceBracketPosition.INSIDE
        span[0].bracket_position = AbsenceBracketPosition.START
        span[-1].bracket_position = AbsenceBracketPosition.END

    return items
