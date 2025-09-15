import os
import sys
# Ensure python can find the app module
BaseDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BaseDir not in sys.path:
    sys.path.append(BaseDir)
# Import necessary modules for creating tables
from app.database import Base, engine
from app.models import *
print("Creating tables...")
Base.metadata.create_all(bind=engine)
print("Tables created successfully.")