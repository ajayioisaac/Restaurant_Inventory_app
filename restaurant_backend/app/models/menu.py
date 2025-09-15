from sqlalchemy import Column, Integer, String, DECIMAL, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class Menu(Base):
    __tablename__ = 'menu'

    menu_id = Column(Integer, primary_key=True, index=True)
    menu_name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    price = Column(DECIMAL(10, 2), nullable=False)
    item_id = Column(Integer, ForeignKey('inventory.item_id', ondelete='CASCADE'))
    is_active = Column(Integer, default=True)  # 1 for active, 0 for inactive
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

inventory = relationship("Inventory", back_populates="menu_items", cascade="all, delete")

    
