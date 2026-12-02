import re

import allure
import pytest
from allure import severity_level as S
from playwright.sync_api import expect

pytestmark = [
    pytest.mark.ui,
    allure.epic("Web UI"),
    allure.feature("Checkout"),
    allure.tag("ui", "checkout"),
]

PRODUCTS = ["Sauce Labs Backpack", "Sauce Labs Bike Light"]


@pytest.mark.smoke
@allure.story("Purchase")
@allure.title("User buys two products end to end")
@allure.severity(S.BLOCKER)
@allure.tag("smoke", "e2e")
@allure.description("Cart → customer info → overview → order. Checks that total = item total + tax.")
def test_full_checkout(inventory_page):
    for product in PRODUCTS:
        inventory_page.add_to_cart(product)

    cart = inventory_page.open_cart()
    with allure.step("Check the cart contents"):
        assert cart.names() == PRODUCTS

    checkout = cart.checkout().fill_info("John", "Doe", "100000")
    expect(checkout.page).to_have_url(re.compile(r"/checkout-step-two\.html$"))

    with allure.step("Check order totals add up"):
        assert checkout.subtotal() == checkout.item_prices_sum()
        assert checkout.total() == round(checkout.subtotal() + checkout.tax(), 2)

    checkout.finish()
    with allure.step("Check the order is complete and the cart is empty"):
        expect(checkout.complete_header).to_have_text("Thank you for your order!")
        expect(checkout.cart_badge).to_be_hidden()


@allure.story("Form validation")
@allure.title("Checkout form validation: {missing} is required")
@allure.severity(S.NORMAL)
@allure.description("Negative check: an empty required field shows an error and keeps the user on step one.")
@pytest.mark.parametrize(
    ("missing", "first", "last", "postal"),
    [
        pytest.param("First Name", "", "Doe", "100000", id="first-name"),
        pytest.param("Last Name", "John", "", "100000", id="last-name"),
        pytest.param("Postal Code", "John", "Doe", "", id="postal-code"),
    ],
)
def test_checkout_form_validation(inventory_page, missing, first, last, postal):
    checkout = inventory_page.add_to_cart(PRODUCTS[0]).open_cart().checkout()

    checkout.fill_info(first, last, postal)

    with allure.step(f"Check error: '{missing} is required'"):
        expect(checkout.error).to_have_text(f"Error: {missing} is required")
        expect(checkout.page).to_have_url(re.compile(r"/checkout-step-one\.html$"))
