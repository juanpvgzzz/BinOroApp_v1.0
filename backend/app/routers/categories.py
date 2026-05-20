from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import AdminUser, CurrentUser
from app.database.connection import get_db
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryOut
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryOut])
def list_categories(_: CurrentUser, db: Session = Depends(get_db)):
    return category_service.get_all_categories(db)


@router.get("/{category_id}", response_model=CategoryOut)
def get_category(category_id: int, _: CurrentUser, db: Session = Depends(get_db)):
    return category_service.get_category_by_id(db, category_id)


@router.post("", response_model=CategoryOut, status_code=201)
def create_category(_: AdminUser, data: CategoryCreate, db: Session = Depends(get_db)):
    return category_service.create_category(db, data)


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryUpdate, _: AdminUser, db: Session = Depends(get_db)):
    return category_service.update_category(db, category_id, data)


@router.delete("/{category_id}")
def delete_category(category_id: int, _: AdminUser, db: Session = Depends(get_db)):
    detail = category_service.delete_category(db, category_id)
    return {"detail": detail}
