import time
from abc import ABC
from datetime import datetime

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

from tests.TestConstants import TEST_PASSWORD, TEST_PORT, TEST_USERNAME


class SeleniumTestBaseClass(ABC):
    @staticmethod
    def get_base_url() -> str:
        return f'http://127.0.0.1:{TEST_PORT}'

    @staticmethod
    def build_url(path: str):
        return f'{SeleniumTestBaseClass.get_base_url()}{path}'

    @staticmethod
    def login(selenium, path: str | None = None, username=TEST_USERNAME, password=TEST_PASSWORD) -> None:
        url = SeleniumTestBaseClass.build_url(path) if path is not None else SeleniumTestBaseClass.get_base_url()
        selenium.get(url)

        selenium.find_element(By.ID, 'username').send_keys(username)
        selenium.find_element(By.ID, 'password').send_keys(password)
        selenium.find_elements(By.TAG_NAME, 'button')[0].click()

        if path is None:
            now = datetime.now()
            assert selenium.current_url.endswith(f'/workouts/{now.year}/{now.month}')
        else:
            assert '/login' not in selenium.current_url

    @staticmethod
    def logout(selenium) -> None:
        selenium.find_element(By.CLASS_NAME, 'user-name-max-width').click()
        WebDriverWait(selenium, 5).until(expected_conditions.visibility_of_element_located((By.ID, 'button-logout')))
        selenium.find_element(By.ID, 'button-logout').click()

    @staticmethod
    def click_button_by_id(selenium, buttonId: str) -> None:
        button = selenium.find_element(By.ID, buttonId)
        selenium.execute_script('arguments[0].scrollIntoView();', button)
        time.sleep(1)
        button.click()
