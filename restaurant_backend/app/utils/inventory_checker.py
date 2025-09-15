from sqlalchemy.orm import Session
from app.models.inventory import Inventory

def get_low_stock_items(db: Session):
    """
    Retrieve items from the inventory that are below the reorder level.
    
    Args:
        db (Session): The database session.
    
    Returns:
        List[Inventory]: A list of Inventory items that are below the reorder level.
    """
    return db.query(Inventory).filter(Inventory.quantity < Inventory.reorder_level).all()