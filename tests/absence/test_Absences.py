from datetime import date

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait

from sporttracker.absence.AbsenceEntity import Absence
from sporttracker.absence.AbsenceType import AbsenceType
from sporttracker.db import db
from sporttracker.user.UserEntity import Language, User, create_user
from tests.SeleniumTestBaseClass import SeleniumTestBaseClass
from tests.TestConstants import TEST_PASSWORD, TEST_USERNAME


@pytest.fixture(autouse=True)
def prepare_test_data(app):
    with app.app_context():
        create_user(TEST_USERNAME, TEST_PASSWORD, False, Language.ENGLISH, 2026)


def add_absence(app, absenceType: AbsenceType, startDate: date, endDate: date, note: str | None = None) -> None:
    with app.app_context():
        user = User.query.filter(User.username == TEST_USERNAME).first()
        db.session.add(Absence(type=absenceType, start_date=startDate, end_date=endDate, note=note, user_id=user.id))
        db.session.commit()


def get_absences(app) -> list[Absence]:
    with app.app_context():
        return Absence.query.all()


class TestAbsencesOverview(SeleniumTestBaseClass):
    def test_absences_page_no_entries(self, server, selenium: WebDriver):
        self.login(selenium)
        selenium.get(self.build_url('/absences/'))

        assert 'Absences' in selenium.find_element(By.CLASS_NAME, 'headline-text').text
        assert 'No absences yet' in selenium.find_element(By.CSS_SELECTOR, 'section').text

    def test_absences_page_grouped_by_year(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.VACATION, date(2025, 7, 28), date(2025, 8, 10), 'Summer vacation')
        add_absence(app, AbsenceType.SICKNESS, date(2026, 2, 3), date(2026, 2, 5))
        add_absence(app, AbsenceType.SICKNESS, date(2026, 3, 1), date(2026, 3, 1))

        self.login(selenium)
        selenium.get(self.build_url('/absences/'))

        headlines = [element.text for element in selenium.find_elements(By.CSS_SELECTOR, 'section h3')]
        assert headlines == ['2026', '2025']

        tables = selenium.find_elements(By.CSS_SELECTOR, 'section table')
        assert len(tables[0].find_elements(By.CSS_SELECTOR, 'tbody tr')) == 2
        assert len(tables[1].find_elements(By.CSS_SELECTOR, 'tbody tr')) == 1

        vacationRowText = tables[1].find_element(By.CSS_SELECTOR, 'tbody tr').text
        assert 'Vacation' in vacationRowText
        assert '14' in vacationRowText
        assert 'Summer vacation' in vacationRowText


class TestAbsenceAdd(SeleniumTestBaseClass):
    def __open_add_form(self, selenium: WebDriver):
        self.login(selenium)
        selenium.get(self.build_url('/absences/add'))

        WebDriverWait(selenium, 5).until(
            expected_conditions.text_to_be_present_in_element((By.CLASS_NAME, 'headline-text'), 'New Absence')
        )

    @staticmethod
    def __set_date(selenium: WebDriver, elementId: str, value: str) -> None:
        dateInput = selenium.find_element(By.ID, elementId)
        dateInput.clear()
        dateInput.send_keys(value)

    def test_add_absence_valid(self, server, selenium: WebDriver, app):
        self.__open_add_form(selenium)

        Select(selenium.find_element(By.ID, 'absence-type')).select_by_value('VACATION')
        self.__set_date(selenium, 'absence-start-date', '2026-07-28')
        self.__set_date(selenium, 'absence-end-date', '2026-08-10')
        selenium.find_element(By.ID, 'absence-note').send_keys('Summer vacation')
        selenium.find_element(By.CSS_SELECTOR, 'section form button').click()

        WebDriverWait(selenium, 5).until(
            expected_conditions.text_to_be_present_in_element((By.CLASS_NAME, 'headline-text'), 'Absences')
        )

        assert len(selenium.find_elements(By.CSS_SELECTOR, 'tbody tr')) == 1

        absences = get_absences(app)
        assert len(absences) == 1
        assert absences[0].type == AbsenceType.VACATION
        assert absences[0].start_date == date(2026, 7, 28)
        assert absences[0].end_date == date(2026, 8, 10)
        assert absences[0].note == 'Summer vacation'

    def test_add_absence_empty_note_is_stored_as_none(self, server, selenium: WebDriver, app):
        self.__open_add_form(selenium)

        self.__set_date(selenium, 'absence-start-date', '2026-02-03')
        self.__set_date(selenium, 'absence-end-date', '2026-02-05')
        selenium.find_element(By.CSS_SELECTOR, 'section form button').click()

        WebDriverWait(selenium, 5).until(
            expected_conditions.text_to_be_present_in_element((By.CLASS_NAME, 'headline-text'), 'Absences')
        )

        absences = get_absences(app)
        assert len(absences) == 1
        assert absences[0].type == AbsenceType.SICKNESS
        assert absences[0].note is None

    def test_add_absence_end_date_is_moved_along_with_start_date(self, server, selenium: WebDriver):
        self.__open_add_form(selenium)

        self.__set_date(selenium, 'absence-end-date', '2026-02-05')
        self.__set_date(selenium, 'absence-start-date', '2026-03-01')

        endDateInput = selenium.find_element(By.ID, 'absence-end-date')
        assert endDateInput.get_attribute('value') == '2026-03-01'
        assert endDateInput.get_attribute('min') == '2026-03-01'


class TestAbsenceEdit(SeleniumTestBaseClass):
    def __open_edit_form(self, selenium: WebDriver):
        self.login(selenium)
        selenium.get(self.build_url('/absences/edit/1'))

        WebDriverWait(selenium, 5).until(
            expected_conditions.text_to_be_present_in_element((By.CLASS_NAME, 'headline-text'), 'Edit Absence')
        )

    def test_edit_absence_valid(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.SICKNESS, date(2026, 2, 3), date(2026, 2, 5), 'Flu')

        self.__open_edit_form(selenium)

        assert selenium.find_element(By.ID, 'absence-start-date').get_attribute('value') == '2026-02-03'
        assert selenium.find_element(By.ID, 'absence-end-date').get_attribute('value') == '2026-02-05'

        noteInput = selenium.find_element(By.ID, 'absence-note')
        assert noteInput.get_attribute('value') == 'Flu'
        noteInput.clear()
        noteInput.send_keys('Cold')
        selenium.find_element(By.CSS_SELECTOR, 'section form button').click()

        WebDriverWait(selenium, 5).until(
            expected_conditions.text_to_be_present_in_element((By.CLASS_NAME, 'headline-text'), 'Absences')
        )

        assert 'Cold' in selenium.find_element(By.CSS_SELECTOR, 'section').text
        assert get_absences(app)[0].note == 'Cold'

    def test_edit_absence_unknown_id(self, server, selenium: WebDriver):
        self.login(selenium)
        selenium.get(self.build_url('/absences/edit/42'))

        assert len(selenium.find_elements(By.ID, 'absence-start-date')) == 0


class TestAbsenceDelete(SeleniumTestBaseClass):
    def test_delete_absence(self, server, selenium: WebDriver, app):
        add_absence(app, AbsenceType.SICKNESS, date(2026, 2, 3), date(2026, 2, 5))

        self.login(selenium)
        selenium.get(self.build_url('/absences/'))

        selenium.find_element(By.CSS_SELECTOR, 'a[data-bs-toggle="modal"]').click()
        WebDriverWait(selenium, 5).until(
            expected_conditions.visibility_of_element_located((By.CSS_SELECTOR, '.button-delete-modal-action'))
        )
        selenium.find_element(By.CSS_SELECTOR, '.button-delete-modal-action').click()

        WebDriverWait(selenium, 5).until(
            expected_conditions.text_to_be_present_in_element((By.CSS_SELECTOR, 'section'), 'No absences yet')
        )
        assert len(get_absences(app)) == 0
