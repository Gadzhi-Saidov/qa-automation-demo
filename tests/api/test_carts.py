import allure
import pytest

from api.models import Cart, Product

pytestmark = [pytest.mark.api, allure.feature("Carts API")]


@pytest.mark.smoke
@allure.title("Adding products creates a cart with correct totals")
def test_add_cart(api):
    items = [{"id": 1, "quantity": 2}, {"id": 2, "quantity": 1}]

    response = api.add_cart(user_id=1, items=items)

    assert response.status_code == 201
    # Totals are checked inside the Cart model validators
    cart = Cart.model_validate(response.json())
    assert cart.userId == 1
    assert [(p.id, p.quantity) for p in cart.products] == [(i["id"], i["quantity"]) for i in items]


@allure.title("Cart uses current product prices")
def test_cart_prices_match_catalog(api):
    cart = Cart.model_validate(api.add_cart(user_id=1, items=[{"id": 5, "quantity": 3}]).json())
    product = Product.model_validate(api.product(5).json())

    assert cart.products[0].price == product.price
