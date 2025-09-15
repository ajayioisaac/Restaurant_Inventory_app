from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.database import get_db
from app.models.order import Order
from app.models.menu import Menu
from app.models.inventory import Inventory
from app.core.deps import require_role
from app.models.user import User
from datetime import date, timedelta
import datetime
import io
from app.utils.pdf_generator import generate_sales_pdf, generate_order_report

router = APIRouter(prefix="/reports", tags=["Reports & Analytics"])

@router.get("/daily-sales")
def daily_sales(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Admin", 'Cashier']))
):
    """
    This endpoint retrieves daily sales data.
     - Creates a session via Depends(get_db)
     - Executes a query to calculate total sales for the current day
     - Returns the total sales amount
    """
    try:
        result = (
            db.query(
                func.date(Order.created_at).label("date"),
                func.sum(Order.total_amount).label("total_sales"),
                func.count(Order.id).label("order_count")
            )
            .group_by(func.date(Order.created_at))
            .order_by(func.date(Order.created_at).desc())
            .all()
        )
        result = [
            {"date": str(r.date), "total_sales": float(r.total_sales), "order_count": r.order_count}
            for r in result
        ]
    
    except Exception as e:
        return {"status": "error", "message": str(e)}

@router.get("/weekly-sales", dependencies=[Depends(require_role(["Admin", 'Manager']))])
def weekly_sales(db: Session = Depends(get_db)):
    week_start = date.today() - timedelta(days=7)
    week_end = date.today()
    sales = db.query(
        func.sum(Order.total_amount),
        func.count(Order.id)
    ).filter(
        Order.created_at >= week_start,
        Order.created_at < week_end
    ).first()
    if sales is None:
        total_revenue = 0.0
        total_orders = 0
    else:
        total_revenue = float(sales[0] or 0)
        total_orders = sales[1] or 0
    return {
        "week_start": str(week_start),
        "total_revenue": total_revenue,
        "total_orders": total_orders,
    }

@router.get("/monthly-sales")
def monthly_sales(db: Session = Depends(get_db)):
    """
    This endpoint retrieves monthly sales data.
     - Creates a session via Depends(get_db)
     - Executes a query to calculate total sales for the current month
     - Returns the total sales amount
    """
    try:
        result = (
            db.query(
                func.strftime('%Y-%m', Order.created_at).label("month"),
                func.sum(Order.total_amount).label("total_sales"),
                func.count(Order.id).label("order_count")
            )
            .group_by(func.strftime('%Y-%m', Order.created_at))
            .order_by(func.strftime('%Y-%m', Order.created_at).desc())
            .all()
        )
        result = [
            {"month": str(r.month), "total_sales": float(r.total_sales), "order_count": r.order_count}
            for r in result
        ]
    
    except Exception as e:
        return {"status": "error", "message": str(e)}
    
    return result

@router.get("/top-items")
def top_items(db: Session = Depends(get_db), limit: int = 5):
    """
    This endpoint retrieves the top-selling menu items.
     - Creates a session via Depends(get_db)
     - Executes a query to get the top items based on order count
     - Returns a list of top items with their sales count
    """
    try:
        result = (
            db.query(
                Menu.name,
                func.sum(Order.quantity).label("total_sold"),
                func.sum(Order.total_amount).label("total_revenue")
            )
            .join(Menu, Menu.menu_id == Order.menu_id)
            .group_by(Menu.menu_name)
            .order_by(func.sum(Order.quantity).desc())
            .limit(limit)
            .all()
        )
        result = [
            {"menu_name": r.menu_name, "total_sold": r.total_sold, "total_revenue": float(r.total_revenue)} 
            for r in result
            ]

    except Exception as e:
        return {"status": "error", "message": str(e)}
    
    return result

@router.get("/low-stock", dependencies=[Depends(require_role(["Admin", "Manager"]))])
def low_stock_alerts(db: Session=Depends(get_db)):
    low_stock_items = db.query(Inventory).filter(Inventory.quantity <=5).all()
    if not low_stock_items:
        return {"message": "All inventory levels are sufficient."}
    return {
        "status": "alert",
        "low_stock_items":[
        {"item_id": item.item_id, "item_name": item.item_name, "quantity": item.quantity}
        for item in low_stock_items
    ]
    }

@router.get("/sales/csv")
def download_sales_csv(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Admin", 'Manager']))
):
    """
    This endpoint generates a CSV report of daily sales.
     - Creates a session via Depends(get_db)
     - Calls the generate_order_report function to create CSV content
     - Returns the CSV content as a file response
    """
    today = datetime.datetime.utcnow().date()
    orders = db.query(Order).filter(
        and_(
            Order.created_at >= start_date, 
            Order.created_at <= end_date
        )
    ).all()
    if not orders:
        raise HTTPException(status_code=404, detail="No orders found for the specified date range")
    csv_content = generate_order_report(orders)
    
    return StreamingResponse(
        io.BytesIO(csv_content), 
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=sales_report.csv"}
    )

@router.get("/sales/pdf")
def download_sales_pdf(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Admin", 'Manager']))
):
    """
    This endpoint generates a PDF report of sales within a date range.
     - Creates a session via Depends(get_db)
     - Calls the generate_sales_pdf function to create PDF content
     - Returns the PDF content as a file response
    """
    orders = db.query(Order).filter(
        and_(
            Order.created_at >= start_date, 
            Order.created_at <= end_date
        )
    ).all()
    if not orders:
        raise HTTPException(status_code=404, detail="No orders found for the specified date range")
    
    pdf_content = generate_sales_pdf(orders, str(start_date), str(end_date))
    
    return StreamingResponse(
        io.BytesIO(pdf_content), 
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=sales_report.pdf"}
    )