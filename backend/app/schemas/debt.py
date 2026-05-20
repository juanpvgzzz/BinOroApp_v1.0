from datetime import datetime

from pydantic import BaseModel, Field


class DebtCreate(BaseModel):
    user_id: int
    amount: float = Field(gt=0)
    description: str | None = None
    due_date: datetime | None = None
    order_id: int | None = None


class DebtPay(BaseModel):
    pass


class DebtOut(BaseModel):
    id: int
    user_id: int
    user_name: str | None = None
    order_id: int | None = None
    amount: float
    description: str | None = None
    due_date: datetime | None = None
    is_paid: bool
    created_at: datetime
    updated_at: datetime
    paid_at: datetime | None = None

    model_config = {"from_attributes": True}
