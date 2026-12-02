import allure
import pytest

from api.models import Category, ErrorResponse, Product, ProductList

pytestmark = [pytest.mark.api, allure.feature("Products API")]


@pytest.mark.smoke
@allure.title("Product list matches the contract")
def test_products_list(api):
    response = api.products(limit=10)

    assert response.status_code == 200
    data = ProductList.model_validate(response.json())
    assert len(data.products) == data.limit == 10
    assert len({p.id for p in data.products}) == 10, "product ids must be unique"


@allure.title("Pagination: skip={skip}, limit={limit}")
@pytest.mark.parametrize(("skip", "limit"), [(0, 5), (10, 5), (50, 20)])
def test_products_pagination(api, skip, limit):
    data = ProductList.model_validate(api.products(limit=limit, skip=skip).json())

    assert data.skip == skip
    assert [p.id for p in data.products] == list(range(skip + 1, skip + limit + 1))


@allure.title("Single product by id")
def test_product_by_id(api):
    response = api.product(1)

    assert response.status_code == 200
    product = Product.model_validate(response.json())
    assert product.id == 1


@allure.title("Unknown product id returns 404")
@pytest.mark.parametrize("product_id", [0, 999999])
def test_product_not_found(api, product_id):
    response = api.product(product_id)

    assert response.status_code == 404
    error = ErrorResponse.model_validate(response.json())
    assert error.message == f"Product with id '{product_id}' not found"


@allure.title("Search '{query}' returns only matching products")
@pytest.mark.parametrize("query", ["phone", "laptop"])
def test_search(api, query):
    data = ProductList.model_validate(api.search_products(query).json())

    assert data.total > 0
    for product in data.products:
        text = f"{product.title} {product.description} {product.category}".lower()
        assert query in text, f"'{product.title}' does not match '{query}'"


@allure.title("Search with no matches returns an empty list")
def test_search_no_results(api):
    data = ProductList.model_validate(api.search_products("zzzxxqq-no-such-product").json())

    assert data.total == 0
    assert data.products == []


@allure.title("Categories list matches the contract")
def test_categories(api):
    response = api.categories()

    assert response.status_code == 200
    categories = [Category.model_validate(c) for c in response.json()]
    assert len(categories) > 0
    assert all(str(c.url).endswith(f"/products/category/{c.slug}") for c in categories)
