from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.inventory import InventoryCreate, InventoryUpdate, InventoryResponse
from app.models import Inventory
from app.core.deps import require_role
from app.models.user import User

router = APIRouter(prefix="/inventory", tags=["inventory"])

@router.get("/", dependencies=[Depends(require_role(["manager", "admin"]))])
def create_inventory_item(
    item: InventoryCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["manager", "admin"]))
):
    new_item = Inventory(**item.dict())
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item

# Get all inventory items
@router.get("/", response_model=InventoryResponse)
def get_inventory_items(db: Session = Depends(get_db)):
    items = db.query(Inventory).all()
    return items

# Get a specific inventory item by ID
@router.get("/{item_id}", response_model=InventoryResponse)
def get_inventory_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Inventory).filter(Inventory.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

# Update an inventory item
@router.put("/{item_id}", response_model=InventoryResponse)
def update_inventory_item(item_id: int, update: InventoryUpdate, db: Session = Depends(get_db)):
    existing_item = db.query(Inventory).filter(Inventory.id == item_id).first()
    if not existing_item:
        raise HTTPException(status_code=404, detail="Item not found")

    for key, value in update.dict().items():
        setattr(existing_item, key, value)

    db.commit()
    db.refresh(existing_item)
    return existing_item

# Delete an inventory item
@router.delete("/{item_id}", dependencies=[Depends(require_role(["manager", "admin"]))])
def delete_inventory_item(item_id: int, db: Session = Depends(get_db)):
    existing_item = db.query(Inventory).filter(Inventory.id == item_id).first()
    if not existing_item:
        raise HTTPException(status_code=404, detail="Item not found")

    db.delete(existing_item)
    db.commit()
    return {"detail": "Item deleted successfully"}

