import os
import threading

import pytest
from selenium import webdriver
from selenium.common.exceptions import NoAlertPresentException, WebDriverException
from werkzeug.serving import make_server

from sporttracker.SportTracker import create_test_app
from tests.TestConstants import TEST_PORT

SCREENSHOT_FOLDER_PATH = os.path.join(os.path.dirname(__file__), 'screenshots')


class ServerThread(threading.Thread):
    def __init__(self, app):
        threading.Thread.__init__(self)
        self.server = make_server('127.0.0.1', TEST_PORT, app)
        self.ctx = app.app_context()
        self.ctx.push()

    def run(self):
        print('Starting test server...')
        self.server.serve_forever()

    def shutdown(self):
        print('Shutdown test server...')
        self.server.shutdown()


@pytest.fixture
def app():
    appInstance = create_test_app()
    appInstance.config.update(
        {
            'TESTING': True,
        }
    )

    yield appInstance


@pytest.fixture(scope='session')
def browser():
    options = webdriver.FirefoxOptions()
    options.add_argument('--headless')

    driver = webdriver.Firefox(options=options)
    driver.set_window_size(1920, 1080)

    yield driver

    driver.quit()


@pytest.fixture
def selenium(browser):
    yield browser

    _reset_browser(browser)


def _reset_browser(driver: webdriver.Firefox) -> None:
    try:
        driver.switch_to.alert.dismiss()
    except NoAlertPresentException:
        pass

    driver.delete_all_cookies()
    driver.get('about:blank')


@pytest.fixture
def server(app, selenium):
    serverThread = ServerThread(app)
    serverThread.start()
    yield serverThread
    serverThread.shutdown()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when not in ('setup', 'call') or not report.failed:
        return

    driver = item.funcargs.get('selenium')
    if driver is None:
        return

    os.makedirs(SCREENSHOT_FOLDER_PATH, exist_ok=True)
    try:
        driver.save_screenshot(os.path.join(SCREENSHOT_FOLDER_PATH, f'{item.name}.png'))
    except WebDriverException as e:
        print(f'Could not save screenshot for {item.name}: {e}')
