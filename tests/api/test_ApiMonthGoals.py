from datetime import date

from sporttracker.absence.AbsenceEntity import Absence
from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.db import db
from sporttracker.monthGoal.MonthGoalEntity import MonthGoalDistance
from sporttracker.user.UserEntity import User
from sporttracker.workout.WorkoutType import WorkoutType
from tests.TestConstants import TEST_USERNAME


class TestMonthGoalDistance:
    URL = '/api/v2/monthGoals/monthGoalDistance'

    @staticmethod
    def __build_payload(workout_type='BIKING'):
        return {
            'workout_type': workout_type,
            'year': 2026,
            'month': 1,
            'distance_minimum': 100.0,
            'distance_perfect': 200.0,
        }

    def test_list_empty(self, client):
        response = client.get(self.URL)
        assert response.status_code == 200
        assert response.get_json() == []

    def test_add_valid(self, client):
        response = client.post(self.URL, json=self.__build_payload())
        assert response.status_code == 200
        assert response.get_json() == {'id': 1}

    def test_add_valid_saves_month_goal(self, client, app):
        client.post(self.URL, json=self.__build_payload())

        with app.app_context():
            monthGoals = MonthGoalDistance.query.all()
            assert len(monthGoals) == 1
            assert monthGoals[0].type == WorkoutType.BIKING
            assert monthGoals[0].year == 2026
            assert monthGoals[0].month == 1
            assert monthGoals[0].distance_minimum == 100
            assert monthGoals[0].distance_perfect == 200

    def test_list_after_add(self, client):
        client.post(self.URL, json=self.__build_payload())

        response = client.get(self.URL)
        assert response.status_code == 200
        assert response.get_json() == [
            {
                'id': 1,
                'workout_type': 'BIKING',
                'year': 2026,
                'month': 1,
                'distance_minimum': 100,
                'distance_perfect': 200,
                'distance_minimum_reduced': 100,
                'distance_perfect_reduced': 200,
                'absence_days': 0,
            }
        ]

    def test_list_with_absence_reduction(self, client, app):
        client.post(
            self.URL,
            json={
                'workout_type': 'BIKING',
                'year': 2026,
                'month': 1,
                'distance_minimum': 100 * 1000,
                'distance_perfect': 200 * 1000,
            },
        )

        with app.app_context():
            user = User.query.filter(User.username == TEST_USERNAME).first()
            if user is None:
                raise ValueError(f'Could not find user with username {TEST_USERNAME}')

            user.isMonthGoalAdaptedToSickness = True
            db.session.add(
                Absence(
                    type=AbsenceType.SICKNESS,
                    start_date=date(2026, 1, 1),
                    end_date=date(2026, 1, 5),
                    user_id=user.id,
                )
            )
            db.session.commit()

        response = client.get(self.URL)
        assert response.status_code == 200
        # January has 31 days, 5 absence days --> reduced by 5/31, rounded down to full kilometers
        assert response.get_json() == [
            {
                'id': 1,
                'workout_type': 'BIKING',
                'year': 2026,
                'month': 1,
                'distance_minimum': 100 * 1000,
                'distance_perfect': 200 * 1000,
                'distance_minimum_reduced': 83 * 1000,  # 83.87 km
                'distance_perfect_reduced': 167 * 1000,  # 167.74 km
                'absence_days': 5,
            }
        ]

    def test_add_invalid_workout_type(self, client):
        response = client.post(self.URL, json=self.__build_payload(workout_type='INVALID'))
        assert response.status_code == 400

    def test_add_fitness_workout_type_not_allowed(self, client):
        response = client.post(self.URL, json=self.__build_payload(workout_type='FITNESS'))
        assert response.status_code == 400

    def test_add_invalid_json(self, client):
        response = client.post(self.URL, json={'workout_type': 'BIKING'})
        assert response.status_code == 400


class TestMonthGoalCount:
    URL = '/api/v2/monthGoals/monthGoalCount'

    @staticmethod
    def __build_payload(workout_type='BIKING'):
        return {
            'workout_type': workout_type,
            'year': 2026,
            'month': 1,
            'count_minimum': 3.0,
            'count_perfect': 5.0,
        }

    def test_list_empty(self, client):
        response = client.get(self.URL)
        assert response.status_code == 200
        assert response.get_json() == []

    def test_add_valid(self, client):
        response = client.post(self.URL, json=self.__build_payload())
        assert response.status_code == 200
        assert response.get_json() == {'id': 1}

    def test_list_after_add(self, client):
        client.post(self.URL, json=self.__build_payload())

        response = client.get(self.URL)
        assert response.status_code == 200
        assert response.get_json() == [
            {
                'id': 1,
                'workout_type': 'BIKING',
                'year': 2026,
                'month': 1,
                'count_minimum': 3,
                'count_perfect': 5,
                'count_minimum_reduced': 3,
                'count_perfect_reduced': 5,
                'absence_days': 0,
            }
        ]

    def test_add_fitness_workout_type_allowed(self, client):
        response = client.post(self.URL, json=self.__build_payload(workout_type='FITNESS'))
        assert response.status_code == 200

    def test_add_invalid_workout_type(self, client):
        response = client.post(self.URL, json=self.__build_payload(workout_type='INVALID'))
        assert response.status_code == 400

    def test_add_invalid_json(self, client):
        response = client.post(self.URL, json={'workout_type': 'BIKING'})
        assert response.status_code == 400


class TestMonthGoalDuration:
    URL = '/api/v2/monthGoals/monthGoalDuration'

    @staticmethod
    def __build_payload(workout_type='BIKING'):
        return {
            'workout_type': workout_type,
            'year': 2026,
            'month': 1,
            'duration_minimum': 60.0,
            'duration_perfect': 180.0,
        }

    def test_list_empty(self, client):
        response = client.get(self.URL)
        assert response.status_code == 200
        assert response.get_json() == []

    def test_add_valid(self, client):
        response = client.post(self.URL, json=self.__build_payload())
        assert response.status_code == 200
        assert response.get_json() == {'id': 1}

    def test_list_after_add(self, client):
        client.post(self.URL, json=self.__build_payload())

        response = client.get(self.URL)
        assert response.status_code == 200
        assert response.get_json() == [
            {
                'id': 1,
                'workout_type': 'BIKING',
                'year': 2026,
                'month': 1,
                'duration_minimum': 60,
                'duration_perfect': 180,
                'duration_minimum_reduced': 60,
                'duration_perfect_reduced': 180,
                'absence_days': 0,
            }
        ]

    def test_add_fitness_workout_type_allowed(self, client):
        response = client.post(self.URL, json=self.__build_payload(workout_type='FITNESS'))
        assert response.status_code == 200

    def test_add_invalid_workout_type(self, client):
        response = client.post(self.URL, json=self.__build_payload(workout_type='INVALID'))
        assert response.status_code == 400

    def test_add_invalid_json(self, client):
        response = client.post(self.URL, json={'workout_type': 'BIKING'})
        assert response.status_code == 400
