import json
import logging
import shlex

import allure
import requests

import config

log = logging.getLogger("api")

SECRET_HEADERS = {"authorization", "cookie"}
SECRET_FIELDS = {"password", "accessToken", "refreshToken"}


def _mask(body: str) -> str:
    """Hide passwords and tokens in JSON bodies shown in the report."""
    try:
        data = json.loads(body)
    except ValueError:
        return body
    if isinstance(data, dict):
        data = {k: "***" if k in SECRET_FIELDS else v for k, v in data.items()}
    return json.dumps(data, indent=2, ensure_ascii=False)


class ApiClient:
    """Thin wrapper over requests.Session: base URL, auth, HTTP log and Allure attachments for every call."""

    def __init__(self, base_url: str, token: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers["Content-Type"] = "application/json"
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{path}"
        with allure.step(f"[{method}] {path}"):
            response = self.session.request(method, url, timeout=config.API_TIMEOUT, **kwargs)
            log.info(
                'HTTP Request: %s %s "%s %s" (%.0f ms)',
                method,
                response.request.url,
                response.status_code,
                response.reason,
                response.elapsed.total_seconds() * 1000,
            )
            self._attach(response)
        return response

    @staticmethod
    def _headers(headers) -> str:
        return "\n".join(f"{k}: {'***' if k.lower() in SECRET_HEADERS else v}" for k, v in headers.items())

    @classmethod
    def _attach(cls, response: requests.Response) -> None:
        req = response.request
        body = req.body.decode() if isinstance(req.body, bytes) else (req.body or "")
        body = _mask(body) if body else ""

        curl = ["curl", "-X", req.method, req.url]
        for k, v in req.headers.items():
            if k.lower() in ("content-type", "authorization"):
                curl += ["-H", f"{k}: {'Bearer ***' if k.lower() == 'authorization' else v}"]
        if body:
            curl += ["-d", json.dumps(json.loads(body))]
        allure.attach(shlex.join(curl), "curl", allure.attachment_type.TEXT)

        allure.attach(f"{req.method} {req.url}\n\n{cls._headers(req.headers)}", "request", allure.attachment_type.TEXT)
        if body:
            allure.attach(body, "request body", allure.attachment_type.JSON)

        allure.attach(
            f"{response.status_code} {response.reason} ({response.elapsed.total_seconds() * 1000:.0f} ms)\n\n"
            f"{cls._headers(response.headers)}",
            "response",
            allure.attachment_type.TEXT,
        )
        try:
            allure.attach(_mask(response.text), "response body", allure.attachment_type.JSON)
        except ValueError:
            allure.attach(response.text, "response body", allure.attachment_type.TEXT)

    def get(self, path: str, **kwargs) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self.request("POST", path, **kwargs)

    # --- endpoints: one readable Allure step per business action ---

    @allure.step("Log in as {username}")
    def login(self, username: str, password: str) -> requests.Response:
        return self.post("/auth/login", json={"username": username, "password": password})

    @allure.step("Get current user profile")
    def me(self) -> requests.Response:
        return self.get("/auth/me")

    @allure.step("Get product list: limit={limit}, skip={skip}")
    def products(self, limit: int = 30, skip: int = 0) -> requests.Response:
        return self.get("/products", params={"limit": limit, "skip": skip})

    @allure.step("Get product by id {product_id}")
    def product(self, product_id: int) -> requests.Response:
        return self.get(f"/products/{product_id}")

    @allure.step("Search products: {query}")
    def search_products(self, query: str) -> requests.Response:
        return self.get("/products/search", params={"q": query})

    @allure.step("Get product categories")
    def categories(self) -> requests.Response:
        return self.get("/products/categories")

    @allure.step("Create cart for user {user_id}")
    def add_cart(self, user_id: int, items: list[dict]) -> requests.Response:
        return self.post("/carts/add", json={"userId": user_id, "products": items})

    def close(self) -> None:
        self.session.close()
