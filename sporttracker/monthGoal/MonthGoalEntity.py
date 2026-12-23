import calendar
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from typing import ClassVar

from flask_babel import format_datetime, ngettext
from flask_login import current_user
from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from sporttracker.absence.AbsenceMonthEntry import get_number_of_absence_days_by_year_and_month
from sporttracker.db import db
from sporttracker.helpers.Helpers import format_decimal, format_duration
from sporttracker.workout.WorkoutEntity import get_workouts_by_year_and_month_by_type
from sporttracker.workout.WorkoutType import WorkoutType


@dataclass(frozen=True)
class MonthGoalAbsenceReduction:
    absence_days: int
    days_in_month: int

    def is_active(self) -> bool:
        return self.absence_days > 0

    def reduce(self, value: int, unit: int = 1) -> int:
        """
        Reduces the given value proportionally to the number of absence days in the month.
        The result is rounded down to a multiple of unit (e.g. 1000 for full kilometers if value is in meters).
        If no reduction is active the value is returned unchanged.
        """
        if not self.is_active():
            return value

        remainingDays = self.days_in_month - self.absence_days
        return value * remainingDays // (self.days_in_month * unit) * unit


def calculate_percentage(actual: float, goal: float) -> float:
    # a goal that was reduced to zero due to absences counts as reached
    if goal <= 0:
        return 100.0

    return actual / goal * 100


@dataclass
class MonthGoalSummary(ABC):
    id: int
    type: WorkoutType
    name: str
    percentage: float
    color: str
    absence_days: int

    def is_reduced_by_absences(self) -> bool:
        return self.absence_days > 0

    def get_absence_reduction_info(self) -> str:
        return ngettext(
            'Goal reduced from %(original)s due to %(num)d absence day',
            'Goal reduced from %(original)s due to %(num)d absence days',
            self.absence_days,
            original=self.get_original_goal_perfect_formatted(),
        )

    @abstractmethod
    def get_actual_value_formatted(self) -> str:
        pass

    @abstractmethod
    def get_original_goal_perfect_formatted(self) -> str:
        pass


@dataclass
class MonthGoalDistanceSummary(MonthGoalSummary):
    type_name: ClassVar[str] = 'DISTANCE'
    icon: ClassVar[str] = 'route'
    is_outlined_icon: ClassVar[bool] = True

    goal_distance_minimum: float
    goal_distance_perfect: float
    actual_distance: float
    original_goal_distance_minimum: float
    original_goal_distance_perfect: float

    def get_actual_value_formatted(self) -> str:
        value = str(int(self.actual_distance))

        if len(value) == 1:
            return f'&nbsp;&nbsp;{value} km'
        elif len(value) == 2:
            return f'&nbsp;{value} km'
        else:
            return f'{value} km'

    def get_original_goal_perfect_formatted(self) -> str:
        return f'{format_decimal(self.original_goal_distance_perfect, decimals=1)} km'


@dataclass
class MonthGoalCountSummary(MonthGoalSummary):
    type_name: ClassVar[str] = 'COUNT'
    icon: ClassVar[str] = 'format_list_numbered'
    is_outlined_icon: ClassVar[bool] = False

    goal_count_minimum: float
    goal_count_perfect: float
    actual_count: float
    original_goal_count_minimum: float
    original_goal_count_perfect: float

    def get_actual_value_formatted(self) -> str:
        return f'{self.actual_count} / {self.goal_count_perfect}'

    def get_original_goal_perfect_formatted(self) -> str:
        return f'{int(self.original_goal_count_perfect)}x'


@dataclass
class MonthGoalDurationSummary(MonthGoalSummary):
    type_name: ClassVar[str] = 'DURATION'
    icon: ClassVar[str] = 'timer'
    is_outlined_icon: ClassVar[bool] = True

    goal_duration_minimum: float
    goal_duration_perfect: float
    actual_duration: float
    original_goal_duration_minimum: float
    original_goal_duration_perfect: float

    def get_actual_value_formatted(self) -> str:
        return f'{format_duration(int(self.actual_duration))} h'

    def get_original_goal_perfect_formatted(self) -> str:
        return f'{format_duration(int(self.original_goal_duration_perfect))} h'


class MonthGoal(db.Model):  # type: ignore[name-defined]
    __abstract__ = True
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    type = db.Column(db.Enum(WorkoutType))
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    month: Mapped[int] = mapped_column(Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)

    @abstractmethod
    def get_summary(self) -> MonthGoalSummary:
        pass

    @abstractmethod
    def get_reduced_minimum(self, reduction: MonthGoalAbsenceReduction) -> int:
        """
        Returns the minimum goal reduced by the given absence reduction.
        """

    @abstractmethod
    def get_reduced_perfect(self, reduction: MonthGoalAbsenceReduction) -> int:
        """
        Returns the perfect goal reduced by the given absence reduction.
        """

    def get_absence_reduction(self) -> MonthGoalAbsenceReduction:
        __, daysInMonth = calendar.monthrange(self.year, self.month)
        absenceDays = get_number_of_absence_days_by_year_and_month(
            self.year, self.month, current_user.get_absence_types_for_month_goal_reduction()
        )
        return MonthGoalAbsenceReduction(absence_days=absenceDays, days_in_month=daysInMonth)


class MonthGoalDistance(MonthGoal):
    distance_minimum: Mapped[int] = mapped_column(Integer, nullable=False)
    distance_perfect: Mapped[int] = mapped_column(Integer, nullable=False)

    def get_summary(self) -> MonthGoalDistanceSummary:
        workouts = get_workouts_by_year_and_month_by_type(self.year, self.month, [self.type])

        actualDistance = 0
        if workouts:
            actualDistance = sum([t.distance for t in workouts])

        reduction = self.get_absence_reduction()
        distanceMinimum = self.get_reduced_minimum(reduction)
        distancePerfect = self.get_reduced_perfect(reduction)

        color = self.__determine_color(actualDistance, distanceMinimum, distancePerfect)
        name = format_datetime(date(year=self.year, month=self.month, day=1), format='MMMM yyyy')
        percentage = calculate_percentage(actualDistance, distancePerfect)
        return MonthGoalDistanceSummary(
            id=self.id,
            type=self.type,
            name=name,
            goal_distance_minimum=distanceMinimum / 1000,
            goal_distance_perfect=distancePerfect / 1000,
            actual_distance=actualDistance / 1000,
            original_goal_distance_minimum=self.distance_minimum / 1000,
            original_goal_distance_perfect=self.distance_perfect / 1000,
            percentage=percentage,
            color=color,
            absence_days=reduction.absence_days,
        )

    def get_reduced_minimum(self, reduction: MonthGoalAbsenceReduction) -> int:
        return reduction.reduce(self.distance_minimum, unit=1000)  # full kilometers

    def get_reduced_perfect(self, reduction: MonthGoalAbsenceReduction) -> int:
        return reduction.reduce(self.distance_perfect, unit=1000)  # full kilometers

    @staticmethod
    def __determine_color(actualDistance: float, distanceMinimum: int, distancePerfect: int) -> str:
        if actualDistance >= distancePerfect:
            return 'bg-success'
        elif actualDistance >= distanceMinimum:
            return 'bg-warning'

        return 'bg-danger'

    def __repr__(self):
        return (
            f'MonthGoalDistance('
            f'id: {self.id}, '
            f'type: {self.type}, '
            f'year: {self.year}, '
            f'month: {self.month}, '
            f'distance_minimum: {self.distance_minimum}, '
            f'distance_perfect: {self.distance_perfect}, '
            f'user_id: {self.user_id})'
        )


class MonthGoalCount(MonthGoal):
    count_minimum: Mapped[int] = mapped_column(Integer, nullable=False)
    count_perfect: Mapped[int] = mapped_column(Integer, nullable=False)

    def get_summary(self) -> MonthGoalCountSummary:
        workouts = get_workouts_by_year_and_month_by_type(self.year, self.month, [self.type])

        actualCount = 0
        if workouts:
            actualCount = len(workouts)

        reduction = self.get_absence_reduction()
        countMinimum = self.get_reduced_minimum(reduction)
        countPerfect = self.get_reduced_perfect(reduction)

        color = self.__determine_color(actualCount, countMinimum, countPerfect)
        name = format_datetime(date(year=self.year, month=self.month, day=1), format='MMMM yyyy')
        percentage = calculate_percentage(actualCount, countPerfect)
        return MonthGoalCountSummary(
            id=self.id,
            type=self.type,
            name=name,
            goal_count_minimum=countMinimum,
            goal_count_perfect=countPerfect,
            actual_count=actualCount,
            original_goal_count_minimum=self.count_minimum,
            original_goal_count_perfect=self.count_perfect,
            percentage=percentage,
            color=color,
            absence_days=reduction.absence_days,
        )

    def get_reduced_minimum(self, reduction: MonthGoalAbsenceReduction) -> int:
        return reduction.reduce(self.count_minimum)

    def get_reduced_perfect(self, reduction: MonthGoalAbsenceReduction) -> int:
        return reduction.reduce(self.count_perfect)

    @staticmethod
    def __determine_color(actualCount: float, countMinimum: int, countPerfect: int) -> str:
        if actualCount >= countPerfect:
            return 'bg-success'
        elif actualCount >= countMinimum:
            return 'bg-warning'

        return 'bg-danger'

    def __repr__(self):
        return (
            f'MonthGoalCount('
            f'id: {self.id}, '
            f'type: {self.type}, '
            f'year: {self.year}, '
            f'month: {self.month}, '
            f'count_minimum: {self.count_minimum}, '
            f'count_perfect: {self.count_perfect}, '
            f'user_id: {self.user_id})'
        )


class MonthGoalDuration(MonthGoal):
    duration_minimum: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_perfect: Mapped[int] = mapped_column(Integer, nullable=False)

    def get_summary(self) -> MonthGoalDurationSummary:
        try:
            workouts = get_workouts_by_year_and_month_by_type(self.year, self.month, [self.type])
        except ValueError:
            workouts = []

        actualDuration = 0
        if workouts:
            actualDuration = sum([t.duration for t in workouts])

        reduction = self.get_absence_reduction()
        durationMinimum = self.get_reduced_minimum(reduction)
        durationPerfect = self.get_reduced_perfect(reduction)

        color = self.__determine_color(actualDuration, durationMinimum, durationPerfect)
        name = format_datetime(date(year=self.year, month=self.month, day=1), format='MMMM yyyy')
        percentage = calculate_percentage(actualDuration, durationPerfect)
        return MonthGoalDurationSummary(
            id=self.id,
            type=self.type,
            name=name,
            goal_duration_minimum=durationMinimum,
            goal_duration_perfect=durationPerfect,
            actual_duration=actualDuration,
            original_goal_duration_minimum=self.duration_minimum,
            original_goal_duration_perfect=self.duration_perfect,
            percentage=percentage,
            color=color,
            absence_days=reduction.absence_days,
        )

    def get_reduced_minimum(self, reduction: MonthGoalAbsenceReduction) -> int:
        return reduction.reduce(self.duration_minimum, unit=60)  # full minutes

    def get_reduced_perfect(self, reduction: MonthGoalAbsenceReduction) -> int:
        return reduction.reduce(self.duration_perfect, unit=60)  # full minutes

    @staticmethod
    def __determine_color(actualDuration: int, durationMinimum: int, durationPerfect: int) -> str:
        if actualDuration >= durationPerfect:
            return 'bg-success'
        elif actualDuration >= durationMinimum:
            return 'bg-warning'

        return 'bg-danger'

    def __repr__(self):
        return (
            f'MonthGoalDuration('
            f'id: {self.id}, '
            f'type: {self.type}, '
            f'year: {self.year}, '
            f'month: {self.month}, '
            f'duration_minimum: {self.duration_minimum}, '
            f'duration_perfect: {self.duration_perfect}, '
            f'user_id: {self.user_id})'
        )
