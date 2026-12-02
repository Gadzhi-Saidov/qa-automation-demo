import re

import allure

from pages.base_page import BasePage


def slug(product_name: str) -> str:
    """'Sauce Labs Backpack' -> 'sauce-labs-backpack' (how saucedemo builds data-test ids)."""
    return product_name.lower().replace(" ", "-")


class InventoryPage(BasePage):
    path = "/inventory.html"

    def __init__(self, page):
        super().__init__(page)
        self.items = page.get_by_test_id("inventory-item")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.sort_select = page.get_by_test_id("product-sort-container")
        self.cart_link = page.get_by_test_id("shopping-cart-link")

    @allure.step("Add '{product_name}' to the cart")
    def add_to_cart(self, product_name: str):
        self.page.get_by_test_id(f"add-to-cart-{slug(product_name)}").click()
        return self

    @allure.step("Remove '{product_name}' from the cart")
    def remove_from_cart(self, product_name: str):
        self.page.get_by_test_id(f"remove-{slug(product_name)}").click()
        return self

    @allure.step("Sort products by '{option}'")
    def sort_by(self, option: str):
        """option: az | za | lohi | hilo"""
        self.sort_select.select_option(option)
        return self

    def names(self) -> list[str]:
        return self.item_names.all_inner_texts()

    def prices(self) -> list[float]:
        return [float(re.sub(r"[^\d.]", "", p)) for p in self.item_prices.all_inner_texts()]

    @allure.step("Open the cart")
    def open_cart(self):
        from pages.cart_page import CartPage

        self.cart_link.click()
        return CartPage(self.page)
