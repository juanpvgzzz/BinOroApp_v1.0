from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import AdminUser, CurrentUser
from app.database.connection import get_db
from app.schemas.product import ProductCreate, ProductUpdate, ProductOut
from app.services import product_service


def _product_to_out(product) -> ProductOut:
    data = {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "brand": product.brand,
        "price": product.price,
        "stock": product.stock,
        "unit": product.unit,
        "image_url": product.image_url,
        "category_id": product.category_id,
        "category_name": product.category.name if product.category else None,
        "is_active": product.is_active,
        "created_at": product.created_at,
        "updated_at": product.updated_at,
    }
    return ProductOut(**data)


router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=list[ProductOut])
def list_products(
    _: CurrentUser,
    category_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    products = product_service.get_all_products(db, category_id)
    return [_product_to_out(p) for p in products]


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, _: CurrentUser, db: Session = Depends(get_db)):
    p = product_service.get_product_by_id(db, product_id)
    return _product_to_out(p)


@router.post("", response_model=ProductOut, status_code=201)
def create_product(_: AdminUser, data: ProductCreate, db: Session = Depends(get_db)):
    p = product_service.create_product(db, data)
    db.refresh(p)
    return _product_to_out(p)


@router.put("/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductUpdate, _: AdminUser, db: Session = Depends(get_db)):
    p = product_service.update_product(db, product_id, data)
    db.refresh(p)
    return _product_to_out(p)


@router.delete("/{product_id}")
def delete_product(product_id: int, _: AdminUser, db: Session = Depends(get_db)):
    product_service.delete_product(db, product_id)
    return {"detail": "Producto desactivado"}
