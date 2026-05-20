from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import AdminUser, AdminOrEmployee, CurrentUser
from app.database.connection import get_db
from app.schemas.user import UserCreate, UserUpdate, UserOut
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=list[UserOut])
def list_users(_: AdminUser, db: Session = Depends(get_db)):
    return user_service.get_all_users(db)


@router.get("/customers", response_model=list[UserOut])
def list_customers(_: AdminOrEmployee, db: Session = Depends(get_db)):
    return user_service.get_customers(db)


@router.post("", response_model=UserOut, status_code=201)
def create_user(_: AdminUser, data: UserCreate, db: Session = Depends(get_db)):
    return user_service.create_user(db, data)


@router.put("/{user_id}", response_model=UserOut)
def update_user(user_id: int, data: UserUpdate, _: AdminUser, db: Session = Depends(get_db)):
    return user_service.update_user(db, user_id, data)


@router.delete("/{user_id}")
def delete_user(user_id: int, _: AdminUser, db: Session = Depends(get_db)):
    user_service.delete_user(db, user_id)
    return {"detail": "Usuario desactivado"}
