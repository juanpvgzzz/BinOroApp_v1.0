from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.debt import Debt
from app.models.user import User, UserRole
from app.schemas.debt import DebtCreate


def _get_debt(db: Session, debt_id: int) -> Debt:
    debt = db.get(Debt, debt_id)
    if not debt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deuda no encontrada")
    return debt


def get_all_debts(db: Session, current_user: User) -> list[Debt]:
    query = db.query(Debt)
    if current_user.role == UserRole.CUSTOMER:
        query = query.filter(Debt.user_id == current_user.id)
    return query.order_by(Debt.created_at.desc()).all()


def get_debt_by_id(db: Session, debt_id: int, current_user: User) -> Debt:
    debt = _get_debt(db, debt_id)
    if current_user.role == UserRole.CUSTOMER and debt.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes permiso para ver esta deuda")
    return debt


def create_debt(db: Session, data: DebtCreate) -> Debt:
    user = db.get(User, data.user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")

    if user.role != UserRole.CUSTOMER:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se pueden crear deudas a usuarios con rol CUSTOMER",
        )

    debt = Debt(
        user_id=data.user_id,
        order_id=data.order_id,
        amount=data.amount,
        description=data.description,
        due_date=data.due_date,
    )
    db.add(debt)
    db.commit()
    db.refresh(debt)
    return debt


def pay_debt(db: Session, debt_id: int) -> Debt:
    debt = _get_debt(db, debt_id)
    if debt.is_paid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La deuda ya está pagada")

    debt.is_paid = True
    debt.paid_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(debt)
    return debt


def delete_debt(db: Session, debt_id: int) -> None:
    debt = _get_debt(db, debt_id)
    debt.is_paid = True
    db.commit()
