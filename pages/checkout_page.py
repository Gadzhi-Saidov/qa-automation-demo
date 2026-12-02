import re

import allure

from pages.base_page import BasePage


def money(text: str) -> float:
    """'Item total: $39.98' -> 39.98"""
    return float(re.search(r"\$([\d.]+)", text).group(1))


class CheckoutPage(BasePage):
    """Covers all three checkout steps: info, overview and complete."""

    def __init__(self, page):
        super().__init__(page)
        # step 1: your information
        self.first_name = page.get_by_test_id("firstName")
        self.last_name = page.get_by_test_id("lastName")
        self.postal_code = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.error = page.get_by_test_id("error")
        # step 2: overview
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.subtotal_label = page.get_by_test_id("subtotal-label")
        self.tax_label = page.get_by_test_id("tax-label")
        self.total_label = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_test_id("finish")
        # step 3: complete
        self.complete_header = page.get_by_test_id("complete-header")

    @allure.step("Fill in customer info: {first} {last}, {postal}")
    def fill_info(self, first: str, last: str, postal: str):
        self.first_name.fill(first)
        self.last_name.fill(last)
        self.postal_code.fill(postal)
        self.continue_button.click()
        return self

    def item_prices_sum(self) -> float:
        return round(sum(money(p) for p in self.item_prices.all_inner_texts()), 2)

    def subtotal(self) -> float:
        return money(self.subtotal_label.inner_text())

    def tax(self) -> float:
        return money(self.tax_label.inner_text())

    def total(self) -> float:
        return money(self.total_label.inner_text())

    @allure.step("Finish the order")
    def finish(self):
        self.finish_button.click()
        return self
