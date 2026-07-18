import pytest
import allure
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager

from config import env, data


@pytest.fixture(scope="session")
def base_url_ui():
    return env.UI_BASE_URL


@pytest.fixture(scope="session")
def base_url_api():
    return env.FULL_API_URL


@pytest.fixture
def valid_headers():
    return {
        "Authorization": f"Bearer {data.VALID_TOKEN}",
        "Content-Type": "application/json"
    }


@pytest.fixture
def invalid_auth_headers():
    return {
        "Authorization": f"Bearer {data.INVALID_TOKEN}",
        "Content-Type": "application/json"
    }


@allure.step("Выполняем GET-запрос к {endpoint}")
def do_get(base_url, endpoint, params=None, headers=None):
    url = f"{base_url}{endpoint}"
    resp = requests.get(url, params=params, headers=headers, timeout=10)
    return resp


@allure.step("Выполняем POST-запрос к {endpoint} с payload={payload}")
def do_post(base_url, endpoint, payload=None, headers=None):
    url = f"{base_url}{endpoint}"
    resp = requests.post(url, json=payload, headers=headers, timeout=10)
    return resp


@pytest.fixture
def driver():
    options = None
    service = None

    if env.BROWSER.lower() == "firefox":
        from selenium.webdriver.firefox.options import Options
        options = Options()
        if env.HEADLESS:
            options.add_argument("--headless")
        service = FirefoxService(GeckoDriverManager().install())
        driver = webdriver.Firefox(service=service, options=options)
    else:
        from selenium.webdriver.chrome.options import Options
        options = Options()
        if env.HEADLESS:
            options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)

    driver.maximize_window()
    driver.implicitly_wait(10)

    yield driver

    driver.quit()
