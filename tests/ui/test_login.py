import re

import allure
import pytest
from allure import severity_level as S
from playwright.sync_api import expect

pytestmark = [
    pytest.mark.ui,
    allure.epic("Web UI"),
    allure.feature("Login"),
    allure.tag("ui", "login"),
]


@pytest.mark.smoke
@allure.story("Successful login")
@allure.title("Standard user logs in and sees the product catalog")
@allure.severity(S.BLOCKER)
@allure.tag("smoke")
@allure.description("A valid user lands on the catalog with all 6 products.")
def test_successful_login(login_page):
    inventory = login_page.login("standard_user")

    with allure.step("Check the catalog is open"):
        expect(login_page.page).to_have_url(re.compile(r"/inventory\.html$"))
        expect(inventory.title).to_have_text("Products")
        expect(inventory.items).to_have_count(6)


@allure.story("Login validation")
@allure.title("Login is rejected: {case}")
@allure.severity(S.CRITICAL)
@allure.description("Negative check: an error is shown and the user stays on the login page.")
@pytest.mark.parametrize(
    ("case", "username", "password", "error"),
    [
        pytest.param(
            "locked out user",
            "locked_out_user",
            "secret_sauce",
            "Sorry, this user has been locked out.",
            id="locked-out-user",
        ),
        pytest.param(
            "wrong password",
            "standard_user",
            "wrong_password",
            "Username and password do not match",
            id="wrong-password",
        ),
        pytest.param("empty username", "", "secret_sauce", "Username is required", id="empty-username"),
        pytest.param("empty password", "standard_user", "", "Password is required", id="empty-password"),
    ],
)
def test_login_rejected(login_page, case, username, password, error):
    login_page.login(username, password)

    with allure.step(f"Check error: '{error}'"):
        expect(login_page.error).to_contain_text(error)
        expect(login_page.page).not_to_have_url(re.compile(r"/inventory\.html$"))


@allure.story("Access control")
@allure.title("Inventory page is closed to anonymous users")
@allure.severity(S.CRITICAL)
@allure.tag("security")
@allure.description("Opening a protected page without login shows an error instead of the catalog.")
def test_inventory_requires_login(page):
    with allure.step("Open /inventory.html without logging in"):
        page.goto("/inventory.html")

    with allure.step("Check access is denied"):
        expect(page.get_by_test_id("error")).to_contain_text(
            "You can only access '/inventory.html' when you are logged in"
        )
