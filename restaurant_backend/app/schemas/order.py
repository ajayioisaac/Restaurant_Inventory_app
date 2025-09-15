from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class OrderBase(BaseModel):
    menu_id: int
    quantity: int

class OrderCreate(OrderBase):
    pass

class OrderUpdate(OrderBase):
    status: str

class OrderResponse(OrderBase):
    order_id: int
    total_amount: float
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True # Enable ORM mode to read data from SQLAlchemy models
