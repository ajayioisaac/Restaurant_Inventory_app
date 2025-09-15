from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.database import get_db
from datetime import datetime
import hashlib

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # check if user already exists
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    # hash the password
    password_hash = hashlib.sha256(user.password_hash.encode()).hexdigest()

    new_user = User(
        username=user.username,
        email=user.email,
        role=user.role,
        password_hash=password_hash,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.get("/{user_id}", response_model=list[UserResponse])
def list_users(user_id: int, db: Session = Depends(get_db)):
    return db.query(User).filter(User.id == user_id).all()