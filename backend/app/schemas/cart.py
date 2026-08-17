from decimal import Decimal
from pydantic import BaseModel


class CartItemOut(BaseModel):
    sku_id: int
    quantity: int
    product_name: str
    spec_name: str
    price: Decimal
    cover_image: str
    stock: int


class CartOut(BaseModel):
    items: list[CartItemOut]
    total_amount: Decimal


class CartAddRequest(BaseModel):
    sku_id: int
    quantity: int = 1


class CartUpdateRequest(BaseModel):
    quantity: int
