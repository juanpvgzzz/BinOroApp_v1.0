from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.models.user import User, UserRole
from app.services.product_service import get_product_by_id
from app.schemas.order import OrderCreate, OrderUpdateStatus


def _get_order(db: Session, order_id: int) -> Order:
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pedido no encontrado")
    return order


def get_all_orders(db: Session, current_user: User) -> list[Order]:
    query = db.query(Order)
    if current_user.role == UserRole.CUSTOMER:
        query = query.filter(Order.user_id == current_user.id)
    return query.order_by(Order.created_at.desc()).all()


def get_order_by_id(db: Session, order_id: int, current_user: User) -> Order:
    order = _get_order(db, order_id)
    if current_user.role == UserRole.CUSTOMER and order.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tienes permiso para ver este pedido")
    return order


def create_order(db: Session, data: OrderCreate, current_user: User) -> Order:
    user_id = data.user_id

    if current_user.role == UserRole.CUSTOMER:
        if user_id is None:
            user_id = current_user.id
        elif user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No puedes crear pedidos para otros usuarios",
            )

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Se requiere el ID del cliente (user_id) para crear un pedido",
        )

    if not data.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El pedido debe contener al menos un producto",
        )

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")

    order = Order(user_id=data.user_id, status=OrderStatus.PENDING, total=0.0)
    db.add(order)
    db.flush()

    total = 0.0
    for item_data in data.items:
        product = get_product_by_id(db, item_data.product_id)
        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El producto '{product.name}' no está disponible",
            )
        if product.stock < item_data.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stock insuficiente para '{product.name}'. Disponible: {product.stock}",
            )

        unit_price = product.price
        subtotal = unit_price * item_data.quantity

        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item_data.quantity,
            unit_price=unit_price,
            subtotal=subtotal,
        )
        db.add(order_item)

        product.stock -= item_data.quantity
        total += subtotal

    order.total = total
    db.commit()
    db.refresh(order)
    return order


def update_order_status(db: Session, order_id: int, data: OrderUpdateStatus) -> Order:
    order = _get_order(db, order_id)

    if data.status == OrderStatus.CANCELLED and order.status != OrderStatus.CANCELLED:
        for item in order.items:
            product = item.product
            product.stock += item.quantity

    order.status = data.status
    db.commit()
    db.refresh(order)
    return order


def delete_order(db: Session, order_id: int) -> None:
    order = _get_order(db, order_id)
    if order.status != OrderStatus.CANCELLED:
        for item in order.items:
            product = item.product
            product.stock += item.quantity
    db.delete(order)
    db.commit()
