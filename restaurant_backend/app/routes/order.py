import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.order import Order
from app.models.menu import Menu
from app.schemas.order import OrderResponse, OrderCreate, OrderUpdate
from app.core.deps import require_role
from app.models.user import User
from app.models.customer import Customer
from app.models.menu import Menu
from app.utils.pdf_generator import generate_receipt_pdf
from app.main import broadcast_order_update
import asyncio

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/", response_model=OrderResponse)
async def create_order(
    order: OrderCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Cashier", "Manager", "Admin"]))
):
    try:
        # Check menu item exists
        menu_item = db.query(Menu).filter(Menu.menu_id == order.menu_id, Menu.is_active == True).first()
        if menu_item is None:
            raise HTTPException(status_code=404, detail="Menu item not found or inactive")

        # Check inventory for linked item via relationship
        if menu_item.inventory:
            current_qty = menu_item.inventory.quantity
            print(f"DEBUG: Current inventory quantity for item {menu_item.item_id}: {current_qty}")

            if current_qty < order.quantity:
                raise HTTPException(status_code=400, detail="Not enough inventory for this order")
            
            # deduct from inventory
            menu_item.inventory.quantity -= order.quantity
            print(f"DEBUG: Inventory quantity after deduction: {menu_item.inventory.quantity}")
        
        # Calculate total price and create order
        total_amount = float(menu_item.menu_price) * order.quantity
        
        # Create order
        db_order = Order(
            menu_id=order.menu_id,
            quantity=order.quantity,
            total_amount=total_amount,
            status="pending"
        )

        db.add(db_order)
        db.commit()
        db.refresh(db_order)

        # Broadcast to Websocket
        await broadcast_order_update({
            "order_id": db_order.order_id,
            "menu_id": db_order.menu_id,
            "qualtity": db_order.quantity,
            "total_amount": str(db_order.total_amount),
            "status": db_order.status
        })

        return db_order
    
    except HTTPException:
        db.rollback()
        raise
    
    except Exception as e:
        db.rollback()
        print(f"ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    
@router.put("/{order_id}", response_model=OrderUpdate)
def update_order(
    order_id: int,
    order: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Cashier", "Manager", "Admin"]))
):
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status:
        setattr(db_order, "status", order.status)
    if order.quantity is not None:
        setattr(db_order, "quantity", order.quantity)
        db_order.total_amount = db_order.menu.menu_price * order.quantity
    
    db.commit()
    db.refresh(db_order)
    return db_order

 
@router.get("/{order_id}/receipt")
def download_receipt(
    order_id: int,
    db: Session = Depends(get_db),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    menu_item = db.query(Menu).filter(Menu.id == order.menu_id).first()
    if not menu_item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    customer = db.query(Customer).filter(Customer.id == order.customer_id).first() 

    pdf_data = generate_receipt_pdf(order, menu_item, customer)

    return StreamingResponse(
        io.BytesIO(pdf_data), 
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename=receipt_{order.id}.pdf"}
    )

