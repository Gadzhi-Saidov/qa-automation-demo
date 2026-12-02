import json

import allure
import requests

import config


class ApiClient:
    """Thin wrapper over requests.Session: base URL, auth and Allure logging of every call."""

    def __init__(self, base_url: str, token: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers["Content-Type"] = "application/json"
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{path}"
        with allure.step(f"{method} {path}"):
            response = self.session.request(method, url, timeout=config.API_TIMEOUT, **kwargs)
            self._attach(response)
        return response

    @staticmethod
    def _attach(response: requests.Response) -> None:
        req = response.request
        allure.attach(
            f"{req.method} {req.url}\n\n{req.body.decode() if isinstance(req.body, bytes) else req.body or ''}",
            name="request",
            attachment_type=allure.attachment_type.TEXT,
        )
        try:
            body = json.dumps(response.json(), indent=2, ensure_ascii=False)
        except ValueError:
            body = response.text
        allure.attach(
            f"{response.status_code} ({response.elapsed.total_seconds():.2f}s)\n\n{body}",
            name="response",
            attachment_type=allure.attachment_type.TEXT,
        )

    def get(self, path: str, **kwargs) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self.request("POST", path, **kwargs)

    # --- endpoints ---

    def login(self, username: str, password: str) -> requests.Response:
        return self.post("/auth/login", json={"username": username, "password": password})

    def me(self) -> requests.Response:
        return self.get("/auth/me")

    def products(self, limit: int = 30, skip: int = 0) -> requests.Response:
        return self.get("/products", params={"limit": limit, "skip": skip})

    def product(self, product_id: int) -> requests.Response:
        return self.get(f"/products/{product_id}")

    def search_products(self, query: str) -> requests.Response:
        return self.get("/products/search", params={"q": query})

    def categories(self) -> requests.Response:
        return self.get("/products/categories")

    def add_cart(self, user_id: int, items: list[dict]) -> requests.Response:
        return self.post("/carts/add", json={"userId": user_id, "products": items})

    def close(self) -> None:
        self.session.close()
