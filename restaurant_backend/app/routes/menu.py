from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.menu import Menu
from app.models.inventory import Inventory
from app.schemas.menu import MenuResponse, MenuCreate, MenuUpdate
from app.core.deps import require_role

router = APIRouter(prefix="/menu", tags=["Menu"])

@router.post("/", dependencies=[Depends(require_role(["manager", "admin"]))])
def create_menu_item(menu_item: MenuCreate, db: Session = Depends(get_db)):
    # Validate that the referenced inventory item exists
    inventory_item = db.query(Inventory).filter(Inventory.id == menu_item.item_id).first()
    if not inventory_item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    
    """
    Create a new menu item.
    """
    new_item = Menu(**menu_item.dict())
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item

@router.get("/", response_model=list[MenuResponse])
def get_menu_items(db: Session = Depends(get_db)):
    """
    Retrieve all menu items.
    """
    items = db.query(Menu).all()
    return items

@router.get("/{item_id}", response_model=MenuResponse)
def get_menu_item(item_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific menu item by ID.
    """
    item = db.query(Menu).filter(Menu.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item

@router.put("/{item_id}", response_model=MenuResponse)
def update_menu_item(item_id: int, menu_item: MenuUpdate, db: Session = Depends(get_db)):
    """
    Update a specific menu item.
    """
    existing_item = db.query(Menu).filter(Menu.id == item_id).first()
    if not existing_item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    for key, value in menu_item.dict().items():
        setattr(existing_item, key, value)

    db.commit()
    db.refresh(existing_item)
    return existing_item

@router.delete("/{item_id}", response_model=dict)
def delete_menu_item(item_id: int, db: Session = Depends(get_db)):
    """
    Delete a specific menu item.
    """
    existing_item = db.query(Menu).filter(Menu.id == item_id).first()
    if not existing_item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    db.delete(existing_item)
    db.commit()
    return {"detail": "Menu item deleted successfully"} 