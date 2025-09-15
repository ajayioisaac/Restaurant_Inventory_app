from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy.orm import validates, session
from sqlalchemy import select


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default='Cashier')
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    email = Column(String(100), unique=True, nullable=False)

@staticmethod
def get_next_user_id(db_session):
    """Fetch the next user ID."""
    last_id= db_session.execute(select(User.user_id).order_by(User.user_id.desc()).limit(1)).scalar()
    return last_id + 1 if last_id is not None else 1

    