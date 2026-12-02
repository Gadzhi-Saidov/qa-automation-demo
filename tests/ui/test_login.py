import re

import allure
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.ui, allure.feature("Login")]


@pytest.mark.smoke
@allure.title("Standard user logs in and sees the product catalog")
def test_successful_login(login_page):
    inventory = login_page.login("standard_user")

    expect(login_page.page).to_have_url(re.compile(r"/inventory\.html$"))
    expect(inventory.title).to_have_text("Products")
    expect(inventory.items).to_have_count(6)


@allure.title("Login is rejected: {case}")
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

    expect(login_page.error).to_contain_text(error)
    expect(login_page.page).not_to_have_url(re.compile(r"/inventory\.html$"))


@allure.title("Inventory page is closed to anonymous users")
def test_inventory_requires_login(page):
    page.goto("/inventory.html")

    expect(page.get_by_test_id("error")).to_contain_text("You can only access '/inventory.html' when you are logged in")
