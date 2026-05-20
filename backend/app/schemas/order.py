from datetime import datetime

from pydantic import BaseModel, Field

from app.models.order import OrderStatus


class OrderCreateItem(BaseModel):
    product_id: int = Field(alias="productId")
    quantity: int = Field(gt=0)

    model_config = {"populate_by_name": True}


class OrderCreate(BaseModel):
    user_id: int | None = Field(default=None, alias="userId")
    items: list[OrderCreateItem]


class OrderUpdateStatus(BaseModel):
    status: OrderStatus


class OrderItemOut(BaseModel):
    id: int
    product_id: int
    product_name: str | None = None
    quantity: int
    unit_price: float
    subtotal: float

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    user_id: int
    user_name: str | None = None
    status: OrderStatus
    total: float
    items: list[OrderItemOut] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
