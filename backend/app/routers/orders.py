from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import AdminUser, AdminOrEmployee, CurrentUser
from app.database.connection import get_db
from app.schemas.order import OrderCreate, OrderUpdateStatus, OrderOut, OrderItemOut
from app.services import order_service


def _order_to_out(order) -> OrderOut:
    items = [
        OrderItemOut(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product.name if item.product else None,
            quantity=item.quantity,
            unit_price=item.unit_price,
            subtotal=item.subtotal,
        )
        for item in order.items
    ]
    return OrderOut(
        id=order.id,
        user_id=order.user_id,
        user_name=order.user.name if order.user else None,
        status=order.status,
        total=order.total,
        items=items,
        created_at=order.created_at,
        updated_at=order.updated_at,
    )


router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("", response_model=list[OrderOut])
def list_orders(current_user: CurrentUser, db: Session = Depends(get_db)):
    orders = order_service.get_all_orders(db, current_user)
    return [_order_to_out(o) for o in orders]


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, current_user: CurrentUser, db: Session = Depends(get_db)):
    o = order_service.get_order_by_id(db, order_id, current_user)
    return _order_to_out(o)


@router.post("", response_model=OrderOut, status_code=201)
def create_order(data: OrderCreate, current_user: CurrentUser, db: Session = Depends(get_db)):
    o = order_service.create_order(db, data, current_user)
    db.refresh(o)
    return _order_to_out(o)


@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(order_id: int, data: OrderUpdateStatus, _: AdminOrEmployee, db: Session = Depends(get_db)):
    o = order_service.update_order_status(db, order_id, data)
    db.refresh(o)
    return _order_to_out(o)


@router.delete("/{order_id}")
def delete_order(order_id: int, _: AdminUser, db: Session = Depends(get_db)):
    order_service.delete_order(db, order_id)
    return {"detail": "Pedido eliminado"}
