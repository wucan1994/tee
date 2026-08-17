from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(32), nullable=False, comment="分类名称")
    icon: Mapped[str | None] = mapped_column(String(512), default=None, comment="分类图标 URL")
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="排序，越小越靠前")
    is_visible: Mapped[int] = mapped_column(default=1, comment="1显示 0隐藏")
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False, server_default=func.now())

    products: Mapped[list["Product"]] = relationship("Product", back_populates="category", lazy="select")


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False, comment="分类 ID")
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="商品名称")
    description: Mapped[str | None] = mapped_column(Text, default=None, comment="商品描述")
    cover_image: Mapped[str] = mapped_column(String(512), nullable=False, comment="主图 URL")
    status: Mapped[str] = mapped_column(
        String(16), nullable=False, default="off_sale", comment="on_sale上架 off_sale下架"
    )
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="排序")
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), onupdate=func.now()
    )

    category: Mapped["Category"] = relationship("Category", back_populates="products")
    skus: Mapped[list["ProductSku"]] = relationship(
        "ProductSku", back_populates="product", lazy="select", order_by="ProductSku.sort"
    )
    images: Mapped[list["ProductImage"]] = relationship(
        "ProductImage", back_populates="product", lazy="select", order_by="ProductImage.sort"
    )

    __table_args__ = (
        Index("idx_category", "category_id"),
        Index("idx_status", "status"),
    )


class ProductSku(Base):
    __tablename__ = "product_skus"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, comment="商品 ID")
    spec_name: Mapped[str] = mapped_column(String(64), nullable=False, comment="规格名称，如 250g")
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, comment="售价")
    original_price: Mapped[float | None] = mapped_column(Numeric(10, 2), default=None, comment="划线原价")
    stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="库存")
    sku_image: Mapped[str | None] = mapped_column(String(512), default=None, comment="规格图片")
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    product: Mapped["Product"] = relationship("Product", back_populates="skus")

    __table_args__ = (Index("idx_product", "product_id"),)


class ProductImage(Base):
    __tablename__ = "product_images"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False)
    url: Mapped[str] = mapped_column(String(512), nullable=False, comment="图片 URL")
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    product: Mapped["Product"] = relationship("Product", back_populates="images")

    __table_args__ = (Index("idx_product_img", "product_id"),)
