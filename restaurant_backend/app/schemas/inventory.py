from pydantic import BaseModel
from datetime import datetime

class InventoryBase(BaseModel):
    """
    Schema for inventory items.

    Attributes:
        item_name (str): Name of the inventory item.
        unit (str): Unit of measurement for the item (e.g., kg, liter, piece).
        category (str): Category to which the item belongs (e.g., beverage, produce).
        quantity (int): Current quantity of the item in stock.
        unit_price (float): Price per unit of the item.
        reorder_level (int): Minimum quantity before reorder is needed.
        supplier_name (str | None): Name of the item's supplier (optional).
    """
    item_name: str
    unit: str
    category: str
    quantity: int
    unit_price: float
    reorder_level: int
    supplier_name: str | None = None

class InventoryCreate(InventoryBase):
    """
    Schema for creating a new inventory item. Inherits all fields from InventoryBase.
    Use this class when adding new items to the inventory.
    """
    pass

class InventoryUpdate(BaseModel):
    unit: str | None = None
    quantity: int | None = None
    unit_price: float | None = None
    reorder_level: int | None = None
    supplier_name: str | None = None

class InventoryResponse(InventoryBase):
    item_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
