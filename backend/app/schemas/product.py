from decimal import Decimal
from pydantic import BaseModel


class CategoryOut(BaseModel):
    id: int
    name: str
    icon: str | None
    sort: int
    is_visible: int

    model_config = {"from_attributes": True}


class SkuOut(BaseModel):
    id: int
    spec_name: str
    price: Decimal
    original_price: Decimal | None
    stock: int
    sku_image: str | None
    sort: int

    model_config = {"from_attributes": True}


class ProductImageOut(BaseModel):
    id: int
    url: str
    sort: int

    model_config = {"from_attributes": True}


class ProductListItem(BaseModel):
    id: int
    category_id: int
    name: str
    cover_image: str
    status: str
    sort: int
    min_price: Decimal | None = None

    model_config = {"from_attributes": True}


class ProductDetail(BaseModel):
    id: int
    category_id: int
    name: str
    description: str | None
    cover_image: str
    status: str
    sort: int
    skus: list[SkuOut]
    images: list[ProductImageOut]

    model_config = {"from_attributes": True}


# --- Admin schemas ---

class CategoryCreate(BaseModel):
    name: str
    icon: str | None = None
    sort: int = 0
    is_visible: int = 1


class CategoryUpdate(BaseModel):
    name: str | None = None
    icon: str | None = None
    sort: int | None = None
    is_visible: int | None = None


class SkuCreate(BaseModel):
    spec_name: str
    price: Decimal
    original_price: Decimal | None = None
    stock: int = 0
    sku_image: str | None = None
    sort: int = 0


class SkuUpdate(BaseModel):
    spec_name: str | None = None
    price: Decimal | None = None
    original_price: Decimal | None = None
    stock: int | None = None
    sku_image: str | None = None
    sort: int | None = None


class ProductCreate(BaseModel):
    category_id: int
    name: str
    description: str | None = None
    cover_image: str
    status: str = "off_sale"
    sort: int = 0
    skus: list[SkuCreate] = []
    image_urls: list[str] = []


class ProductUpdate(BaseModel):
    category_id: int | None = None
    name: str | None = None
    description: str | None = None
    cover_image: str | None = None
    status: str | None = None
    sort: int | None = None
