from pydantic import BaseModel
from datetime import datetime
from app.orders.models import OrderStatus

class OrderBase(BaseModel):
    customer_id: int
    product_id: int
    quantity: int
    total_amount: float

class OrderCreate(OrderBase):
    pass

class Order(OrderBase):
    id: int
    status: OrderStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
