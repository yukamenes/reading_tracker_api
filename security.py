from pwdlib import PasswordHash
import jwt
import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from models import User
from handle_error import raise_http_exception_401

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sqlalchemy.orm import Session

from database import get_db

load_dotenv(".env")

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing!")

ALGORITHM = "HS256"

password_hash = PasswordHash.recommended()

security = HTTPBearer()

def hash_password(password):
    return password_hash.hash(password)

def verify_password(password, hashed_password):
    return password_hash.verify(password, hashed_password)

def create_access_token(data):
    data_copy = data.copy()
    expiration_time = datetime.now(timezone.utc) + timedelta(minutes=30)
    data_copy["exp"] = expiration_time
    return jwt.encode(data_copy, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError: # ! підклас InvalidTokenError, обробляємо першим
        """Спочатку обробляємо конкретний випадок, потім більш загальний, якщо навпаки - 
        InvalidTokenError обробить дві помилки"""
        return None 
    except jwt.InvalidTokenError:
        return None
    return payload

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security),
                        db: Session = Depends(get_db)):
    
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise_http_exception_401()
    
    user_id = payload.get("sub")
    if user_id is None:
        raise_http_exception_401()
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise_http_exception_401()
    
    user_from_db = db.get(User, user_id)
    if user_from_db is None:
        raise_http_exception_401()
    return user_from_db