from playwright.sync_api import Locator, Page


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.goto(self.path)
        return self

    @property
    def title(self) -> Locator:
        return self.page.get_by_test_id("title")

    @property
    def cart_badge(self) -> Locator:
        return self.page.get_by_test_id("shopping-cart-badge")
