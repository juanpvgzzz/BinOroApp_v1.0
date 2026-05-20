from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate
from app.services.category_service import get_category_by_id


def _validate_category(db: Session, category_id: int) -> None:
    category = get_category_by_id(db, category_id)
    if not category.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La categoría no está activa")


def get_all_products(db: Session, category_id: int | None = None) -> list[Product]:
    query = db.query(Product)
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    return query.order_by(Product.created_at.desc()).all()


def get_product_by_id(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return product


def create_product(db: Session, data: ProductCreate) -> Product:
    existing = db.query(Product).filter(Product.name == data.name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El nombre del producto ya existe")

    _validate_category(db, data.category_id)

    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, data: ProductUpdate) -> Product:
    product = get_product_by_id(db, product_id)

    if data.name is not None and data.name != product.name:
        existing = db.query(Product).filter(Product.name == data.name).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El nombre del producto ya existe")
        product.name = data.name

    if data.category_id is not None:
        _validate_category(db, data.category_id)
        product.category_id = data.category_id

    if data.description is not None:
        product.description = data.description
    if data.brand is not None:
        product.brand = data.brand
    if data.price is not None:
        product.price = data.price
    if data.stock is not None:
        product.stock = data.stock
    if data.unit is not None:
        product.unit = data.unit
    if data.image_url is not None:
        product.image_url = data.image_url
    if data.is_active is not None:
        product.is_active = data.is_active

    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    product = get_product_by_id(db, product_id)
    product.is_active = False
    db.commit()
