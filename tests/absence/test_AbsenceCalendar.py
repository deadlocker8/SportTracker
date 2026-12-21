from datetime import date

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver

from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.user.UserEntity import Language, create_user
from tests.absence.test_Absences import add_absence
from tests.SeleniumTestBaseClass import SeleniumTestBaseClass
from tests.TestConstants import TEST_PASSWORD, TEST_USERNAME

CALENDAR_ABSENCE_CELL_SELECTOR = '.calendar-cell[data-bs-toggle="tooltip"]'


@pytest.fixture(autouse=True)
def prepare_test_data(app):
    with app.app_context():
        create_user(TEST_USERNAME, TEST_PASSWORD, False, Language.ENGLISH, 2026)


class TestAbsenceCalendar(SeleniumTestBaseClass):
    def test_calendar_no_absences(self, server, selenium: WebDriver):
        self.login(selenium)
        selenium.get(self.build_url('/charts/calendar/2026'))

        assert len(selenium.find_elements(By.CSS_SELECTOR, CALENDAR_ABSENCE_CELL_SELECTOR)) == 0
        assert len(selenium.find_elements(By.CSS_SELECTOR, '.calendar-legend-cell.absence-day')) == 1
        assert len(selenium.find_elements(By.CSS_SELECTOR, '.calendar-legend-cell.absence-day-with-workout')) == 1

    def test_calendar_absence_is_cut_to_selected_year(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.VACATION, date(2025, 12, 30), date(2026, 1, 2))

        self.login(selenium)
        selenium.get(self.build_url('/charts/calendar/2026'))

        cells = selenium.find_elements(By.CSS_SELECTOR, CALENDAR_ABSENCE_CELL_SELECTOR)
        assert [cell.text for cell in cells] == ['1', '2']

        tooltip = cells[0].get_attribute('data-bs-title')
        assert tooltip is not None
        assert 'Vacation' in tooltip
        assert '12/30/25' in tooltip
        assert '1/2/26' in tooltip

    def test_calendar_overlapping_absences(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.VACATION, date(2026, 3, 1), date(2026, 3, 3))
        add_absence(app, AbsenceType.SICKNESS, date(2026, 3, 3), date(2026, 3, 4))

        self.login(selenium)
        selenium.get(self.build_url('/charts/calendar/2026'))

        cells = selenium.find_elements(By.CSS_SELECTOR, CALENDAR_ABSENCE_CELL_SELECTOR)
        assert [cell.text for cell in cells] == ['1', '2', '3', '4']

        tooltipOverlappingDay = cells[2].get_attribute('data-bs-title')
        assert tooltipOverlappingDay is not None
        assert 'Vacation' in tooltipOverlappingDay
        assert 'Sickness' in tooltipOverlappingDay

    def test_calendar_manage_absences_button(self, server, selenium: WebDriver):
        self.login(selenium)
        selenium.get(self.build_url('/charts/calendar/2026'))

        selenium.find_element(By.CSS_SELECTOR, 'a[href="/absences/"]').click()

        assert 'Absences' in selenium.find_element(By.CLASS_NAME, 'headline-text').text
