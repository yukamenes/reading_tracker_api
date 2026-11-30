from database import *
from models import User, Book

db = SessionLocal()

book = db.get(Book, 1)
if book is not None:
    db.delete(book)
    db.commit()

user_from_db = db.get(User, 1)
if user_from_db is not None:
    db.delete(user_from_db)
    db.commit()

print("User was successfully deleted!")