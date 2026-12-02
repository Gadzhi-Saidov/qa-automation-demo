import re

import allure
import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.ui, allure.feature("Checkout")]

PRODUCTS = ["Sauce Labs Backpack", "Sauce Labs Bike Light"]


@pytest.mark.smoke
@allure.title("User buys two products end to end")
def test_full_checkout(inventory_page):
    for product in PRODUCTS:
        inventory_page.add_to_cart(product)

    cart = inventory_page.open_cart()
    assert cart.names() == PRODUCTS

    checkout = cart.checkout().fill_info("John", "Doe", "100000")
    expect(checkout.page).to_have_url(re.compile(r"/checkout-step-two\.html$"))

    with allure.step("Order totals add up"):
        assert checkout.subtotal() == checkout.item_prices_sum()
        assert checkout.total() == round(checkout.subtotal() + checkout.tax(), 2)

    checkout.finish()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")
    expect(checkout.cart_badge).to_be_hidden()


@allure.title("Checkout form validation: {missing} is required")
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

    expect(checkout.error).to_have_text(f"Error: {missing} is required")
    expect(checkout.page).to_have_url(re.compile(r"/checkout-step-one\.html$"))
