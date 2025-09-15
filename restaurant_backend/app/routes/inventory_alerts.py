from fastapi import APIRouter, Depends
from numpy import require
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.inventory_checker import get_low_stock_items
from app.core.deps import require_role
from app.models.user import User

router = APIRouter(prefix="/inventory_alerts", tags=["Inventory Alerts"])

@router.get("/low_stock", response_model=list)
def low_stock_items(
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_role(["admin", "manager"]))
):
    low_stock_items = get_low_stock_items(db)
    if not low_stock_items:
        return {"message": "All inventory levels are sufficient."}
    
    return {
        "status": "alert",
        "low_stock_items": [
            {"item_id": i.item_id, "item_name": i.item_name, "current_stock": i.quantity, "reorder_level": i.reorder_level}
            for i in low_stock_items
        ]
    }