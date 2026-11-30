from fastapi import Depends, status, APIRouter, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import get_db
from models import User
from schemas import UserCreate, UserResponse
from security import hash_password

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/register", 
             response_model=UserResponse,
             status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db: Session = Depends(get_db)):
    check_user_by_username = db.scalar(select(User).where(User.username == user.username))
    check_user_by_email = db.scalar(select(User).where(User.email == user.email))
    if check_user_by_username is not None or check_user_by_email is not None:
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail="Object already exist"
        )

    secure_password = hash_password(user.password)
    new_user = User(
        username = user.username,
        email = user.email,
        password_hash = secure_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user
    