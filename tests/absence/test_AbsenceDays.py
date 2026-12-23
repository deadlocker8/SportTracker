from datetime import date

import pytest
from flask_login import FlaskLoginClient, login_user

from sporttracker.absence.AbsenceEntity import Absence
from sporttracker.absence.AbsenceMonthEntry import get_number_of_absence_days_by_year_and_month
from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.db import db
from sporttracker.user.UserEntity import Language, User, create_user
from tests.TestConstants import TEST_PASSWORD, TEST_USERNAME


@pytest.fixture(autouse=True)
def prepare_test_data(app):
    app.test_client_class = FlaskLoginClient

    with app.app_context():
        create_user(TEST_USERNAME, TEST_PASSWORD, False, Language.ENGLISH, 2026)
        create_user('USER_2', TEST_PASSWORD, False, Language.ENGLISH, 2026)


class TestAbsenceDays:
    @staticmethod
    def __login_user() -> User:
        user = db.session.get(User, 2)
        if user is None:
            raise ValueError('Could not find user with id 2')

        login_user(user, remember=False)
        return user

    @staticmethod
    def __add_absence(user_id: int, absenceType: AbsenceType, startDate: date, endDate: date) -> None:
        db.session.add(Absence(type=absenceType, start_date=startDate, end_date=endDate, user_id=user_id))
        db.session.commit()

    def test_overlapping_absences_are_counted_once(self, app):
        with app.test_request_context():
            user = self.__login_user()
            self.__add_absence(user.id, AbsenceType.VACATION, date(2025, 9, 1), date(2025, 9, 5))
            self.__add_absence(user.id, AbsenceType.SICKNESS, date(2025, 9, 4), date(2025, 9, 7))
            self.__add_absence(user.id, AbsenceType.SICKNESS, date(2025, 9, 6), date(2025, 9, 6))

            absenceTypes = [AbsenceType.SICKNESS, AbsenceType.VACATION]
            assert get_number_of_absence_days_by_year_and_month(2025, 9, absenceTypes) == 7

    def test_only_days_within_month_are_counted(self, app):
        with app.test_request_context():
            user = self.__login_user()
            self.__add_absence(user.id, AbsenceType.SICKNESS, date(2025, 8, 25), date(2025, 9, 3))
            self.__add_absence(user.id, AbsenceType.SICKNESS, date(2025, 9, 29), date(2025, 10, 10))

            assert get_number_of_absence_days_by_year_and_month(2025, 9, [AbsenceType.SICKNESS]) == 5

    def test_only_given_types_are_counted(self, app):
        with app.test_request_context():
            user = self.__login_user()
            self.__add_absence(user.id, AbsenceType.VACATION, date(2025, 9, 1), date(2025, 9, 5))
            self.__add_absence(user.id, AbsenceType.SICKNESS, date(2025, 9, 10), date(2025, 9, 11))

            assert get_number_of_absence_days_by_year_and_month(2025, 9, [AbsenceType.SICKNESS]) == 2
            assert get_number_of_absence_days_by_year_and_month(2025, 9, [AbsenceType.VACATION]) == 5
            assert get_number_of_absence_days_by_year_and_month(2025, 9, []) == 0
