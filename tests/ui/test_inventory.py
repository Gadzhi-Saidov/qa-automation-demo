import allure
import pytest
from allure import severity_level as S
from playwright.sync_api import expect

pytestmark = [
    pytest.mark.ui,
    allure.epic("Web UI"),
    allure.feature("Product catalog"),
    allure.tag("ui", "catalog"),
]


@allure.story("Sorting")
@allure.title("Sort by name: {option}")
@allure.severity(S.NORMAL)
@allure.description("Product names follow the selected alphabetical order.")
@pytest.mark.parametrize(("option", "reverse"), [("az", False), ("za", True)])
def test_sort_by_name(inventory_page, option, reverse):
    inventory_page.sort_by(option)

    with allure.step("Check the order of names"):
        names = inventory_page.names()
        assert names == sorted(names, reverse=reverse)


@allure.story("Sorting")
@allure.title("Sort by price: {option}")
@allure.severity(S.NORMAL)
@allure.description("Product prices follow the selected order.")
@pytest.mark.parametrize(("option", "reverse"), [("lohi", False), ("hilo", True)])
def test_sort_by_price(inventory_page, option, reverse):
    inventory_page.sort_by(option)

    with allure.step("Check the order of prices"):
        prices = inventory_page.prices()
        assert prices == sorted(prices, reverse=reverse)


@pytest.mark.smoke
@allure.story("Cart badge")
@allure.title("Cart badge counts added and removed items")
@allure.severity(S.CRITICAL)
@allure.tag("smoke")
@allure.description("The header badge shows the number of items and disappears when the cart is empty.")
def test_cart_badge(inventory_page):
    inventory_page.add_to_cart("Sauce Labs Backpack").add_to_cart("Sauce Labs Bike Light")
    with allure.step("Check badge = 2"):
        expect(inventory_page.cart_badge).to_have_text("2")

    inventory_page.remove_from_cart("Sauce Labs Backpack")
    with allure.step("Check badge = 1"):
        expect(inventory_page.cart_badge).to_have_text("1")

    inventory_page.remove_from_cart("Sauce Labs Bike Light")
    with allure.step("Check badge is hidden"):
        expect(inventory_page.cart_badge).to_be_hidden()
