# QA Automation Demo: Playwright + pytest + Pydantic

[![Tests](https://github.com/Gadzhi-Saidov/qa-automation-demo/actions/workflows/tests.yml/badge.svg)](https://github.com/Gadzhi-Saidov/qa-automation-demo/actions/workflows/tests.yml)
[![Allure Report](https://img.shields.io/badge/Allure-report-orange)](https://Gadzhi-Saidov.github.io/qa-automation-demo/)

A test automation framework for an e-commerce product, covering **UI** and **REST API** in one project:

- **UI:** [Swag Labs](https://www.saucedemo.com) demo store: login, catalog, cart, checkout
- **API:** [DummyJSON](https://dummyjson.com): products, search, auth, carts

📊 **Latest test report:** https://Gadzhi-Saidov.github.io/qa-automation-demo/

## Tech stack

| Area | Tools |
|---|---|
| Language | Python 3.12 |
| Test runner | pytest, pytest-xdist (parallel runs), pytest-rerunfailures |
| UI automation | Playwright, Page Object Model |
| API testing | requests, **Pydantic** response contract validation |
| Reporting | Allure: Epic → Feature → Story (`[METHOD] /endpoint`), severity, tags, curl + request/response + HTTP log for every call, screenshots |
| CI/CD | GitHub Actions: lint → API + UI tests (Chromium & Firefox) → Allure report on GitHub Pages |
| Environment | Docker (official Playwright image) |
| Code quality | ruff |

## What's covered (33 tests)

**UI (15)**
- Login: success, locked-out user, wrong password, empty fields, access without login
- Catalog: sorting by name and price (both directions), cart badge counter
- Checkout: full purchase end to end with **total = subtotal + tax** check, form validation

**API (18)**
- Products: contract validation, pagination, get by id, 404 for unknown ids, search, categories
- Auth: login, invalid credentials, Bearer token access, 401 without token
- Carts: cart creation, totals consistency, prices match the catalog

## Highlights

**Contract testing with Pydantic.** Each API response is validated against a model ([api/models.py](api/models.py)): required fields, types, value ranges (`price > 0`, `0 ≤ rating ≤ 5`) and business rules. For example, the `Cart` model checks that `total` equals the sum of item totals and `totalQuantity` matches the items. A renamed field or a wrong number fails the test with a clear message:

```
Value error, cart total 50.0 != sum of items 46.95
```

**Page Object Model.** Tests read like scenarios. Locators live in [pages/](pages/):

```python
def test_full_checkout(inventory_page):
    for product in PRODUCTS:
        inventory_page.add_to_cart(product)

    cart = inventory_page.open_cart()
    checkout = cart.checkout().fill_info("John", "Doe", "100000")

    assert checkout.total() == round(checkout.subtotal() + checkout.tax(), 2)
    checkout.finish()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")
```

**Informative Allure report.** Tests are grouped as *Epic → Feature → Story*, and for the API the story is the endpoint (`API → Products → [GET] /products/{id}`), so the report reads like an API map. Every test has a severity, tags and a one-line description. Every HTTP call is a step with a ready-to-run **curl**, request/response headers and bodies (passwords and tokens masked), plus an HTTP log. UI tests attach the final screen; failed ones get a full-page screenshot and a Playwright trace.

## Project structure

```
├── api/
│   ├── client.py          # API client: base URL, auth, Allure logging
│   └── models.py          # Pydantic models = API contract
├── pages/                 # Page Objects
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py
├── tests/
│   ├── api/               # API tests
│   └── ui/                # UI tests
├── conftest.py            # fixtures, screenshot-on-failure hook
├── config.py              # settings (overridable with env variables)
├── Dockerfile
└── .github/workflows/tests.yml
```

## Running locally

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

pytest -n auto                     # everything, in parallel
pytest -m api                      # API only
pytest -m ui --headed              # UI with a visible browser
pytest -m smoke                    # critical path only
pytest -m ui --browser firefox     # another browser
```

Allure report (needs [Allure CLI](https://allurereport.org/docs/install/)):

```bash
allure serve allure-results
```

## Running in Docker

```bash
docker build -t qa-demo .
docker run --rm qa-demo            # all tests
docker run --rm qa-demo -m api     # any pytest arguments
```

## Configuration

All settings live in [config.py](config.py) and can be overridden with environment variables, e.g. to run against another environment:

```bash
UI_BASE_URL=https://staging.example.com API_BASE_URL=https://api.staging.example.com pytest
```
