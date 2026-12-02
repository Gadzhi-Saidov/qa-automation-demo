import allure
import pytest
from allure import severity_level as S

from api.models import Category, ErrorResponse, Product, ProductList

pytestmark = [
    pytest.mark.api,
    allure.epic("API"),
    allure.feature("Products"),
    allure.tag("api", "products"),
]


@pytest.mark.smoke
@allure.story("[GET] /products")
@allure.title("Base positive check: product list matches the contract")
@allure.severity(S.BLOCKER)
@allure.tag("smoke")
@allure.description("Response is 200, every product matches the Product model, ids are unique.")
def test_products_list(api):
    response = api.products(limit=10)

    with allure.step("Check status and contract"):
        assert response.status_code == 200
        data = ProductList.model_validate(response.json())
    with allure.step("Check page size and unique ids"):
        assert len(data.products) == data.limit == 10
        assert len({p.id for p in data.products}) == 10, "product ids must be unique"


@allure.story("[GET] /products")
@allure.title("Pagination: skip={skip}, limit={limit}")
@allure.severity(S.NORMAL)
@allure.description("The page starts right after the skipped items and holds exactly `limit` products.")
@pytest.mark.parametrize(("skip", "limit"), [(0, 5), (10, 5), (50, 20)])
def test_products_pagination(api, skip, limit):
    data = ProductList.model_validate(api.products(limit=limit, skip=skip).json())

    with allure.step(f"Check ids {skip + 1}..{skip + limit}"):
        assert data.skip == skip
        assert [p.id for p in data.products] == list(range(skip + 1, skip + limit + 1))


@allure.story("[GET] /products/{id}")
@allure.title("Base positive check: product by id")
@allure.severity(S.CRITICAL)
@allure.description("An existing product is returned and matches the Product model.")
def test_product_by_id(api):
    response = api.product(1)

    with allure.step("Check status, contract and id"):
        assert response.status_code == 200
        assert Product.model_validate(response.json()).id == 1


@allure.story("[GET] /products/{id}")
@allure.title("Unknown product id {product_id} returns 404")
@allure.severity(S.NORMAL)
@allure.description("Negative check: a clear error message for an id that does not exist.")
@pytest.mark.parametrize("product_id", [0, 999999])
def test_product_not_found(api, product_id):
    response = api.product(product_id)

    with allure.step("Check 404 and error message"):
        assert response.status_code == 404
        error = ErrorResponse.model_validate(response.json())
        assert error.message == f"Product with id '{product_id}' not found"


@allure.story("[GET] /products/search")
@allure.title("Search '{query}' returns only matching products")
@allure.severity(S.CRITICAL)
@allure.description("Every found product mentions the query in its title, description or category.")
@pytest.mark.parametrize("query", ["phone", "laptop"])
def test_search(api, query):
    data = ProductList.model_validate(api.search_products(query).json())

    with allure.step(f"Check {data.total} results match '{query}'"):
        assert data.total > 0
        for product in data.products:
            text = f"{product.title} {product.description} {product.category}".lower()
            assert query in text, f"'{product.title}' does not match '{query}'"


@allure.story("[GET] /products/search")
@allure.title("Search with no matches returns an empty list")
@allure.severity(S.MINOR)
@allure.description("Negative check: an unknown query gives 0 results, not an error.")
def test_search_no_results(api):
    data = ProductList.model_validate(api.search_products("zzzxxqq-no-such-product").json())

    with allure.step("Check empty result"):
        assert data.total == 0
        assert data.products == []


@allure.story("[GET] /products/categories")
@allure.title("Base positive check: categories list")
@allure.severity(S.NORMAL)
@allure.description("Every category has a slug, a name and a URL that points to its own product list.")
def test_categories(api):
    response = api.categories()

    with allure.step("Check status and contract"):
        assert response.status_code == 200
        categories = [Category.model_validate(c) for c in response.json()]
        assert len(categories) > 0
    with allure.step("Check category URLs"):
        assert all(str(c.url).endswith(f"/products/category/{c.slug}") for c in categories)
