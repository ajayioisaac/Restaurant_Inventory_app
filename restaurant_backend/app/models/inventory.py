from sqlalchemy import Column, Integer, String, DECIMAL, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class Inventory(Base):
    __tablename__ = 'inventory'

    item_id = Column(Integer, primary_key=True, index=True)
    item_name = Column(String(100), unique=True, nullable=False)
    unit = Column(String(50), nullable=False)
    category = Column(String(50), nullable=False)
    quantity = Column(Integer, default=0)
    unit_price = Column(DECIMAL(10, 2), nullable=False, default=0)
    reorder_level = Column(Integer, nullable=False, default=5)
    supplier_name = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    menu_items = relationship("Menu", back_populates="inventory", cascade="all, delete")


