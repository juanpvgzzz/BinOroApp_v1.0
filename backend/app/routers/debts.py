from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import AdminUser, AdminOrEmployee, CurrentUser
from app.database.connection import get_db
from app.schemas.debt import DebtCreate, DebtPay, DebtOut
from app.services import debt_service


def _debt_to_out(debt) -> DebtOut:
    return DebtOut(
        id=debt.id,
        user_id=debt.user_id,
        user_name=debt.user.name if debt.user else None,
        order_id=debt.order_id,
        amount=debt.amount,
        description=debt.description,
        due_date=debt.due_date,
        is_paid=debt.is_paid,
        created_at=debt.created_at,
        updated_at=debt.updated_at,
        paid_at=debt.paid_at,
    )


router = APIRouter(prefix="/debts", tags=["Debts"])


@router.get("", response_model=list[DebtOut])
def list_debts(current_user: CurrentUser, db: Session = Depends(get_db)):
    debts = debt_service.get_all_debts(db, current_user)
    return [_debt_to_out(d) for d in debts]


@router.get("/{debt_id}", response_model=DebtOut)
def get_debt(debt_id: int, current_user: CurrentUser, db: Session = Depends(get_db)):
    d = debt_service.get_debt_by_id(db, debt_id, current_user)
    return _debt_to_out(d)


@router.post("", response_model=DebtOut, status_code=201)
def create_debt(data: DebtCreate, _: AdminOrEmployee, db: Session = Depends(get_db)):
    d = debt_service.create_debt(db, data)
    db.refresh(d)
    return _debt_to_out(d)


@router.patch("/{debt_id}/pay", response_model=DebtOut)
def pay_debt(debt_id: int, _: AdminOrEmployee, db: Session = Depends(get_db)):
    d = debt_service.pay_debt(db, debt_id)
    return _debt_to_out(d)


@router.delete("/{debt_id}")
def delete_debt(debt_id: int, _: AdminUser, db: Session = Depends(get_db)):
    debt_service.delete_debt(db, debt_id)
    return {"detail": "Deuda desactivada"}
