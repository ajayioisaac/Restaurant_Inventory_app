from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from app.database import SessionLocal
from app.models.order import Order
from app.models.menu import Menu
import pandas as pd
import os

def generte_daily_sales_excel():
    db = SessionLocal()
    today = datetime.utcnow().date()
    orders = (
        db.query(Order.order_id, Menu.menu_name, Order.quantity, Order.total_amount, Order.created_at)
        .join(Menu, Menu.menu_id == Order.menu_id)
        .filter(Order.created_at >= datetime(today.year, today.month, today.day))
    )
    if not orders:
        return
    df = pd.DataFrame(orders, columns=["Order ID", "Menu Item", "Quantity", "Total Amount", "Created At"])
    os.makedirs("reports", exist_ok=True)
    filename = f'daily_sales_{today}.xlsx'
    df.to_excel(os.path.join("reports", filename), index=False)
    db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(generte_daily_sales_excel, 'cron', hour=23, minute=59)
    scheduler.start()