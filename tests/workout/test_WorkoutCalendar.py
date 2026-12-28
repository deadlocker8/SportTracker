from datetime import date, datetime

import pytest
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.db import db
from sporttracker.user.UserEntity import Language, User, create_user
from sporttracker.workout.distance.DistanceWorkoutEntity import DistanceWorkout
from sporttracker.workout.WorkoutType import WorkoutType
from tests.absence.test_Absences import add_absence
from tests.SeleniumTestBaseClass import SeleniumTestBaseClass
from tests.TestConstants import TEST_PASSWORD, TEST_USERNAME

CALENDAR_TOOLTIP_CELL_SELECTOR = '.calendar-cell[data-bs-toggle="tooltip"]'
TOOLTIP_WORKOUT_SELECTOR = '.calendar-tooltip .calendar-tooltip-workout'


@pytest.fixture(autouse=True)
def prepare_test_data(app):
    with app.app_context():
        create_user(TEST_USERNAME, TEST_PASSWORD, False, Language.ENGLISH, 2026)


def add_workout(app, name: str, start_time: datetime, workout_type: WorkoutType = WorkoutType.BIKING) -> int:
    with app.app_context():
        user = User.query.filter(User.username == TEST_USERNAME).first()
        workout = DistanceWorkout(
            type=workout_type,
            name=name,
            start_time=start_time,
            duration=3600,
            distance=10000,
            average_heart_rate=130,
            elevation_sum=16,
            user_id=user.id,
            custom_fields={},
        )
        db.session.add(workout)
        db.session.commit()
        return workout.id


class TestWorkoutCalendar(SeleniumTestBaseClass):
    @staticmethod
    def __open_tooltip(selenium: WebDriver) -> None:
        cell = selenium.find_element(By.CSS_SELECTOR, CALENDAR_TOOLTIP_CELL_SELECTOR)
        ActionChains(selenium).move_to_element(cell).perform()
        WebDriverWait(selenium, 5).until(
            expected_conditions.visibility_of_element_located((By.CSS_SELECTOR, '.calendar-tooltip'))
        )

    def test_calendar_tooltip(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.VACATION, date(2026, 5, 3), date(2026, 5, 3))
        add_workout(app, '<b>Evening</b> "Ride"', datetime(2026, 5, 3, 18, 0))
        add_workout(app, 'Morning Run', datetime(2026, 5, 3, 8, 0), WorkoutType.RUNNING)
        add_workout(app, 'Last Year', datetime(2025, 5, 4, 8, 0))

        self.login(selenium, '/charts/calendar/2026')

        cells = selenium.find_elements(By.CSS_SELECTOR, CALENDAR_TOOLTIP_CELL_SELECTOR)
        assert [cell.text for cell in cells] == ['3']

        self.__open_tooltip(selenium)

        names = selenium.find_elements(By.CSS_SELECTOR, f'{TOOLTIP_WORKOUT_SELECTOR} .text-truncate')
        assert [name.text for name in names] == ['Morning Run', '<b>Evening</b> "Ride"']

        tooltip = selenium.find_element(By.CSS_SELECTOR, '.calendar-tooltip')
        assert tooltip.text.index('Vacation') < tooltip.text.index('Morning Run')
        assert len(tooltip.find_elements(By.TAG_NAME, 'a')) == 2

    def test_calendar_click_on_workout_scrolls_to_highlighted_workout(self, server, selenium: WebDriver, app):
        workout_id = add_workout(app, 'Morning Ride', datetime(2026, 5, 3, 8, 0))
        for day in range(10, 20):
            add_workout(app, 'Later Ride', datetime(2026, 5, day, 8, 0))

        self.login(selenium, '/charts/calendar/2026')
        self.__open_tooltip(selenium)

        link = selenium.find_element(By.CSS_SELECTOR, TOOLTIP_WORKOUT_SELECTOR)
        ActionChains(selenium).move_to_element(link).pause(0.5).click().perform()

        WebDriverWait(selenium, 5).until(expected_conditions.url_contains(f'/workouts/2026/5#workout-{workout_id}'))
        WebDriverWait(selenium, 5).until(lambda driver: driver.execute_script('return window.scrollY') > 0)

        highlighted_cards = selenium.find_elements(By.CSS_SELECTOR, '.workout-card:target')
        assert [card.get_attribute('id') for card in highlighted_cards] == [f'workout-{workout_id}']
        assert highlighted_cards[0].value_of_css_property('outline-style') == 'solid'

        is_in_viewport = selenium.execute_script(
            'const card = arguments[0].getBoundingClientRect();'
            'const navbar = document.querySelector("nav.navbar").getBoundingClientRect();'
            'return card.top >= navbar.bottom && card.bottom <= window.innerHeight;',
            highlighted_cards[0],
        )
        assert is_in_viewport
