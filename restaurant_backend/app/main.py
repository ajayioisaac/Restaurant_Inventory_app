from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.routes import user, inventory, menu, order, reports, customers, auth
from app.scheduler import start_scheduler

start_scheduler()
# Import the database session dependency
from app.database import get_db
from app.routes import auth


# Initialize FastAPI app
app = FastAPI(title="Restaurant Management API")

# CORS settings for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # You can restrict to ["http://localhost:3000"]
    allow_credentials=True
    allow_methods=["*"],
    allow_headers=["*"],
)

# Active WebSocket connections
active_connections = []

@app.websocket("/ws/orders")
async def websocket_orders(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            data = await websocket.receive_text() # For incoming messages if needed
            print(f"Received: {data}")
    except WebSocketDisconnect:
        active_connections.remove(websocket)

# Broadcast function
async def broadcast_order_update(order_data: dict):
    """Notify all connected clients of a new order"""
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_json(order_data)
        except:
            disconnected.append(connection)
    for conn in disconnected:
        active_connections.remove(conn)
        
# Register routers
app.include_router(auth.router)  # Assuming auth routes are defined in app/routes/auth.py
app.include_router(user.router)  # Assuming user routes are defined in app/routes/user.py
app.include_router(inventory.router)  # Assuming inventory routes are defined in app/routes/inventory
app.include_router(menu.router)  # Assuming menu routes are defined in app/routes/menu.py
app.include_router(order.router)  # Assuming order routes are defined in app/routes/order.py
app.include_router(reports.router)  # Assuming reports routes are defined in app/routes/reports.py
app.include_router(customers.router)  # Assuming customer routes are defined in app/routes/customers.py

# Root endpoint to verify server is running
@app.get("/")
def root():
    return {"message": "Restaurant Management API is running!"}

# Test database connection
@app.get("/test-db")
def test_db(db: Session = Depends(get_db)):
    """
    This endpoint tests the database connection.
     - Creates a session via Depends(get_db)
     - Executes a simple query to check if the database is reachable
     - Returns a success JSON message if the connection is OK, or an error message if it fails.
     """
    
    try:
        db.execute(text("SELECT 1")) #SQLAlchemy 2.x requires text() for raw SQL queries
        #db.commit()  # Commit the transaction to ensure the connection is valid
        return {"status": "success", "message": "Database connection OK!"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


    