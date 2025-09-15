from pydantic import BaseModel
from datetime import datetime

class MenuBase(BaseModel):
    menu_name: str
    description: str
    price: float
    item_id: int
    is_active: bool = True

class MenuCreate(MenuBase):
    pass

class MenuUpdate(BaseModel):
    price: float | None = None
    is_active: bool | None = None

class MenuResponse(MenuBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        orm_mode = True