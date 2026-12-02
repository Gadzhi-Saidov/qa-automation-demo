import allure
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.ui, allure.feature("Product catalog")]


@allure.title("Sort by name {option}")
@pytest.mark.parametrize(("option", "reverse"), [("az", False), ("za", True)])
def test_sort_by_name(inventory_page, option, reverse):
    inventory_page.sort_by(option)

    names = inventory_page.names()
    assert names == sorted(names, reverse=reverse)


@allure.title("Sort by price {option}")
@pytest.mark.parametrize(("option", "reverse"), [("lohi", False), ("hilo", True)])
def test_sort_by_price(inventory_page, option, reverse):
    inventory_page.sort_by(option)

    prices = inventory_page.prices()
    assert prices == sorted(prices, reverse=reverse)


@pytest.mark.smoke
@allure.title("Cart badge counts added and removed items")
def test_cart_badge(inventory_page):
    inventory_page.add_to_cart("Sauce Labs Backpack").add_to_cart("Sauce Labs Bike Light")
    expect(inventory_page.cart_badge).to_have_text("2")

    inventory_page.remove_from_cart("Sauce Labs Backpack")
    expect(inventory_page.cart_badge).to_have_text("1")

    inventory_page.remove_from_cart("Sauce Labs Bike Light")
    expect(inventory_page.cart_badge).to_be_hidden()
