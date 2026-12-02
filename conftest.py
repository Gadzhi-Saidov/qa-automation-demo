import allure
import pytest

import config
from api.client import ApiClient
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

# ---------- UI ----------


@pytest.fixture(scope="session", autouse=True)
def _test_id_attribute(playwright):
    """saucedemo marks elements with data-test, so get_by_test_id() uses that attribute."""
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "base_url": config.UI_BASE_URL, "viewport": {"width": 1440, "height": 900}}


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def inventory_page(login_page) -> InventoryPage:
    """A page already logged in as standard_user."""
    return login_page.login("standard_user")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach the final screen of every UI test to Allure (a full-page screenshot if it failed)."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call":
        page = item.funcargs.get("page")
        if page is not None and not page.is_closed():
            allure.attach(
                page.screenshot(full_page=report.failed),
                name="screenshot on failure" if report.failed else "final screen",
                attachment_type=allure.attachment_type.PNG,
            )


# ---------- API ----------


@pytest.fixture(scope="session")
def api() -> ApiClient:
    client = ApiClient(config.API_BASE_URL)
    yield client
    client.close()


@pytest.fixture(scope="session")
def auth_api() -> ApiClient:
    """Client with a valid Bearer token (logs in with a separate session, so cookies don't leak)."""
    login_client = ApiClient(config.API_BASE_URL)
    token = login_client.login(config.API_USERNAME, config.API_PASSWORD).json()["accessToken"]
    login_client.close()
    client = ApiClient(config.API_BASE_URL, token=token)
    yield client
    client.close()
