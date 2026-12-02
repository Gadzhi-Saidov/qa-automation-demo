import allure
import pytest
from allure import severity_level as S

from api.models import Cart, Product

pytestmark = [
    pytest.mark.api,
    allure.epic("API"),
    allure.feature("Carts"),
    allure.tag("api", "carts"),
]


@pytest.mark.smoke
@allure.story("[POST] /carts/add")
@allure.title("Base positive check: cart with correct totals")
@allure.severity(S.BLOCKER)
@allure.tag("smoke")
@allure.description(
    "A new cart contains the requested products and quantities. "
    "Totals are checked by the Cart model: item total = price x quantity, cart total = sum of items."
)
def test_add_cart(api):
    items = [{"id": 1, "quantity": 2}, {"id": 2, "quantity": 1}]

    response = api.add_cart(user_id=1, items=items)

    with allure.step("Check 201 and contract (incl. totals)"):
        assert response.status_code == 201
        cart = Cart.model_validate(response.json())
    with allure.step("Check products and quantities"):
        assert cart.userId == 1
        assert [(p.id, p.quantity) for p in cart.products] == [(i["id"], i["quantity"]) for i in items]


@allure.story("[POST] /carts/add")
@allure.title("Cart uses current catalog prices")
@allure.severity(S.CRITICAL)
@allure.description("The price of a product in a new cart equals its price in the catalog.")
def test_cart_prices_match_catalog(api):
    cart = Cart.model_validate(api.add_cart(user_id=1, items=[{"id": 5, "quantity": 3}]).json())
    product = Product.model_validate(api.product(5).json())

    with allure.step(f"Compare cart price {cart.products[0].price} with catalog price {product.price}"):
        assert cart.products[0].price == product.price
