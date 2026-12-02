"""Pydantic models of API responses.

Validating a response against a model checks the contract in one line:
required fields exist, types are right and values are in range. If the backend
renames a field or sends a string instead of a number, the test fails right away.
"""

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator


class Product(BaseModel):
    id: int = Field(gt=0)
    title: str = Field(min_length=1)
    description: str
    category: str
    price: float = Field(gt=0)
    discountPercentage: float = Field(ge=0, le=100)
    rating: float = Field(ge=0, le=5)
    stock: int = Field(ge=0)
    brand: str | None = None  # some products have no brand
    sku: str
    thumbnail: HttpUrl
    images: list[HttpUrl] = Field(min_length=1)


class ProductList(BaseModel):
    products: list[Product]
    total: int = Field(ge=0)
    skip: int = Field(ge=0)
    limit: int = Field(ge=0)


class Category(BaseModel):
    slug: str
    name: str
    url: HttpUrl


class ErrorResponse(BaseModel):
    message: str


class LoginResponse(BaseModel):
    accessToken: str = Field(min_length=20)
    refreshToken: str = Field(min_length=20)
    id: int
    username: str
    email: str
    firstName: str
    lastName: str


class User(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: int
    username: str
    email: str
    firstName: str
    lastName: str
    age: int = Field(gt=0)


class CartItem(BaseModel):
    id: int
    title: str
    price: float = Field(gt=0)
    quantity: int = Field(gt=0)
    total: float
    discountPercentage: float
    discountedPrice: float

    @model_validator(mode="after")
    def total_matches_price_x_quantity(self):
        expected = round(self.price * self.quantity, 2)
        if abs(self.total - expected) >= 0.01:
            raise ValueError(f"item total {self.total} != {self.price} x {self.quantity}")
        return self


class Cart(BaseModel):
    id: int
    userId: int
    products: list[CartItem]
    total: float
    discountedTotal: float
    totalProducts: int
    totalQuantity: int

    @model_validator(mode="after")
    def totals_are_consistent(self):
        items_sum = round(sum(p.total for p in self.products), 2)
        if abs(self.total - items_sum) >= 0.01:
            raise ValueError(f"cart total {self.total} != sum of items {items_sum}")
        if self.totalProducts != len(self.products):
            raise ValueError(f"totalProducts {self.totalProducts} != {len(self.products)} items")
        if self.totalQuantity != sum(p.quantity for p in self.products):
            raise ValueError("totalQuantity does not match the sum of item quantities")
        return self
