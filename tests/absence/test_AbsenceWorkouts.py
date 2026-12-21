from datetime import date

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement

from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.user.UserEntity import Language, create_user
from tests.absence.test_Absences import add_absence
from tests.SeleniumTestBaseClass import SeleniumTestBaseClass
from tests.TestConstants import TEST_PASSWORD, TEST_USERNAME


@pytest.fixture(autouse=True)
def prepare_test_data(app):
    with app.app_context():
        create_user(TEST_USERNAME, TEST_PASSWORD, False, Language.ENGLISH, 2026)


class TestAbsenceWorkouts(SeleniumTestBaseClass):
    @staticmethod
    def __get_absence_cards_of_selected_month(selenium: WebDriver) -> list[WebElement]:
        monthColumns = selenium.find_elements(By.CSS_SELECTOR, 'section .row > .col-lg-6')
        return monthColumns[-1].find_elements(By.CLASS_NAME, 'absence-card')

    def test_absence_card_within_month(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.SICKNESS, date(2026, 3, 2), date(2026, 3, 4), 'Flu')

        self.login(selenium)
        selenium.get(self.build_url('/workouts/2026/3'))

        cards = self.__get_absence_cards_of_selected_month(selenium)
        assert len(cards) == 1

        cardText = cards[0].text
        assert '3/2/26 – 3/4/26' in cardText
        assert '3 days' in cardText

    def test_absence_card_spanning_two_months(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.VACATION, date(2026, 7, 28), date(2026, 8, 10))

        self.login(selenium)

        selenium.get(self.build_url('/workouts/2026/7'))
        cards = self.__get_absence_cards_of_selected_month(selenium)
        assert len(cards) == 1
        assert '7/28/26 – 8/10/26' in cards[0].text
        assert '4 / 14 days' in cards[0].text

        selenium.get(self.build_url('/workouts/2026/8'))
        cards = self.__get_absence_cards_of_selected_month(selenium)
        assert len(cards) == 1
        assert '7/28/26 – 8/10/26' in cards[0].text
        assert '10 / 14 days' in cards[0].text

    def test_overlapping_absences_result_in_separate_cards(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.VACATION, date(2026, 3, 1), date(2026, 3, 10))
        add_absence(app, AbsenceType.SICKNESS, date(2026, 3, 5), date(2026, 3, 6))

        self.login(selenium)
        selenium.get(self.build_url('/workouts/2026/3'))

        cards = self.__get_absence_cards_of_selected_month(selenium)
        assert len(cards) == 2
        assert '10 days' in cards[0].text
        assert '2 days' in cards[1].text

    def test_absence_card_single_day(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.SICKNESS, date(2026, 3, 2), date(2026, 3, 2))

        self.login(selenium)
        selenium.get(self.build_url('/workouts/2026/3'))

        cardText = self.__get_absence_cards_of_selected_month(selenium)[0].text
        assert '3/2/26' in cardText
        assert '–' not in cardText
        assert '1 day' in cardText
