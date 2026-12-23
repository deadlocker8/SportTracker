from datetime import date, datetime

import pytest
from flask_login import FlaskLoginClient, login_user

from sporttracker.absence.AbsenceEntity import Absence
from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.db import db
from sporttracker.monthGoal.MonthGoalEntity import (
    MonthGoalAbsenceReduction,
    MonthGoalCount,
    MonthGoalDistance,
    MonthGoalDuration,
    calculate_percentage,
)
from sporttracker.monthGoal.MonthGoalService import MonthGoalService
from sporttracker.user.UserEntity import Language, User, create_user
from sporttracker.workout.distance.DistanceWorkoutEntity import DistanceWorkout
from sporttracker.workout.WorkoutType import WorkoutType
from tests.TestConstants import TEST_PASSWORD, TEST_USERNAME


class TestMonthGoalAbsenceReduction:
    def test_reduce_without_absence_days_returns_unchanged_value(self) -> None:
        reduction = MonthGoalAbsenceReduction(absence_days=0, days_in_month=30)

        assert not reduction.is_active()
        assert reduction.reduce(200500, unit=1000) == 200500

    def test_reduce_proportionally(self) -> None:
        reduction = MonthGoalAbsenceReduction(absence_days=6, days_in_month=30)

        assert reduction.is_active()
        assert reduction.reduce(200 * 1000, unit=1000) == 160 * 1000

    def test_reduce_rounds_down_distance_to_full_kilometers(self) -> None:
        reduction = MonthGoalAbsenceReduction(absence_days=5, days_in_month=30)
        assert reduction.reduce(200 * 1000, unit=1000) == 166 * 1000

    def test_reduce_rounds_down_count(self) -> None:
        reduction = MonthGoalAbsenceReduction(absence_days=5, days_in_month=30)
        assert reduction.reduce(8) == 6

    def test_reduce_rounds_down_duration_to_full_minutes(self) -> None:
        reduction = MonthGoalAbsenceReduction(absence_days=7, days_in_month=31)
        # 10 h * 24 / 31 = 27870.97 s = 7:44:30 h
        assert reduction.reduce(10 * 3600, unit=60) == 7 * 3600 + 44 * 60

    def test_reduce_whole_month(self) -> None:
        reduction = MonthGoalAbsenceReduction(absence_days=28, days_in_month=28)

        assert reduction.reduce(200 * 1000, unit=1000) == 0
        assert reduction.reduce(1) == 0

    def test_calculate_percentage(self) -> None:
        assert calculate_percentage(50, 200) == 25.0

    def test_calculate_percentage_goal_zero_counts_as_reached(self) -> None:
        assert calculate_percentage(0, 0) == 100.0


@pytest.fixture()
def prepare_users(app):
    app.test_client_class = FlaskLoginClient

    with app.app_context():
        create_user(TEST_USERNAME, TEST_PASSWORD, False, Language.ENGLISH, 2026)
        create_user('USER_2', TEST_PASSWORD, False, Language.ENGLISH, 2026)


@pytest.mark.usefixtures('prepare_users')
class TestMonthGoalAbsenceReductionIntegration:
    @staticmethod
    def __login_user(isAdaptedToSickness: bool, isAdaptedToVacation: bool) -> User:
        user = db.session.get(User, 2)
        if user is None:
            raise ValueError('Could not find user with id 2')

        user.isMonthGoalAdaptedToSickness = isAdaptedToSickness
        user.isMonthGoalAdaptedToVacation = isAdaptedToVacation
        db.session.commit()

        login_user(user, remember=False)
        return user

    @staticmethod
    def __add_absence(user_id: int, absenceType: AbsenceType, startDate: date, endDate: date) -> None:
        db.session.add(Absence(type=absenceType, start_date=startDate, end_date=endDate, user_id=user_id))
        db.session.commit()

    @staticmethod
    def __add_workout(user_id: int, day: int, distance: int) -> None:
        workout = DistanceWorkout(
            type=WorkoutType.BIKING,
            name='Dummy Workout',
            start_time=datetime(year=2025, month=9, day=day, hour=12, minute=0, second=0),
            duration=3600,
            distance=distance,
            average_heart_rate=130,
            elevation_sum=16,
            user_id=user_id,
            custom_fields={},
        )
        db.session.add(workout)
        db.session.commit()

    @staticmethod
    def __add_distance_goal(user_id: int) -> MonthGoalDistance:
        goal = MonthGoalDistance(
            type=WorkoutType.BIKING,
            year=2025,
            month=9,
            user_id=user_id,
            distance_minimum=100 * 1000,
            distance_perfect=200 * 1000,
        )
        db.session.add(goal)
        db.session.commit()
        return goal

    def test_distance_goal_reduced_by_enabled_absence_type_only(self, app):
        with app.test_request_context():
            user = self.__login_user(False, False)
            self.__add_absence(user.id, AbsenceType.SICKNESS, date(2025, 9, 1), date(2025, 9, 5))
            self.__add_absence(user.id, AbsenceType.VACATION, date(2025, 9, 20), date(2025, 9, 25))
            self.__add_workout(user.id, 10, 83 * 1000)
            goal = self.__add_distance_goal(user.id)

            # settings disabled --> no reduction
            summary = goal.get_summary()
            assert summary.absence_days == 0
            assert not summary.is_reduced_by_absences()
            assert summary.goal_distance_minimum == 100
            assert summary.goal_distance_perfect == 200
            assert summary.color == 'bg-danger'

            # only sickness enabled: September has 30 days, 5 sickness days --> reduced by 1/6
            user = self.__login_user(True, False)
            summary = goal.get_summary()
            assert summary.absence_days == 5
            assert summary.is_reduced_by_absences()
            assert summary.goal_distance_minimum == 83  # 83.33
            assert summary.goal_distance_perfect == 166  # 166.67
            assert summary.original_goal_distance_minimum == 100
            assert summary.original_goal_distance_perfect == 200
            assert summary.actual_distance == 83
            assert summary.percentage == pytest.approx(83 / 166 * 100)
            assert summary.color == 'bg-warning'
            assert summary.get_absence_reduction_info() == 'Goal reduced from 200.0 km due to 5 absence days'

    def test_all_goal_types_are_rounded_down_to_their_unit(self, app):
        with app.test_request_context():
            user = self.__login_user(True, False)
            self.__add_absence(user.id, AbsenceType.SICKNESS, date(2025, 9, 1), date(2025, 9, 5))

            distanceGoal = self.__add_distance_goal(user.id)
            countGoal = MonthGoalCount(
                type=WorkoutType.BIKING,
                year=2025,
                month=9,
                user_id=user.id,
                count_minimum=4,
                count_perfect=8,
            )
            durationGoal = MonthGoalDuration(
                type=WorkoutType.BIKING,
                year=2025,
                month=9,
                user_id=user.id,
                duration_minimum=5 * 3600,
                duration_perfect=10 * 3600,
            )
            db.session.add(countGoal)
            db.session.add(durationGoal)
            db.session.commit()

            # reduced by 1/6, rounded down to full km
            distanceSummary = distanceGoal.get_summary()
            assert distanceSummary.goal_distance_perfect == 166  # 166.67

            # reduced by 1/6, rounded down to full count
            countSummary = countGoal.get_summary()
            assert countSummary.goal_count_minimum == 3  # 3.33
            assert countSummary.goal_count_perfect == 6  # 6.67
            assert countSummary.original_goal_count_perfect == 8

            # reduced by 1/6, rounded down to full minutes
            durationSummary = durationGoal.get_summary()
            assert durationSummary.goal_duration_minimum == 4 * 3600 + 10 * 60
            assert durationSummary.goal_duration_perfect == 8 * 3600 + 20 * 60
            assert durationSummary.original_goal_duration_perfect == 10 * 3600

    def test_goal_reduced_to_zero_counts_as_completed(self, app):
        with app.test_request_context():
            user = self.__login_user(True, False)
            self.__add_absence(user.id, AbsenceType.SICKNESS, date(2025, 8, 20), date(2025, 10, 5))
            goal = self.__add_distance_goal(user.id)

            summary = goal.get_summary()

            assert summary.absence_days == 30
            assert summary.goal_distance_minimum == 0
            assert summary.goal_distance_perfect == 0
            assert summary.actual_distance == 0
            assert summary.percentage == 100.0
            assert summary.color == 'bg-success'

            completedGoals = MonthGoalService.get_goal_summaries_for_completed_goals(
                2025, 9, [WorkoutType.BIKING], user.id
            )
            assert [g.id for g in completedGoals] == [goal.id]
