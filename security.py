from pwdlib import PasswordHash
import jwt, os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv(".env")

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing!")

ALGORITHM = "HS256"

password_hash = PasswordHash.recommended()

def hash_password(password):
    return password_hash.hash(password)

def verify_password(password, hashed_password):
    return password_hash.verify(password, hashed_password)

def create_access_token(data):
    data_copy = data.copy()
    expiration_time = datetime.now(timezone.utc) + timedelta(minutes=30)
    data_copy["exp"] = expiration_time
    return jwt.encode(data_copy, SECRET_KEY, algorithm=ALGORITHM)