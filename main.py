from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel, Field
from database import Base, engine, get_db
import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title = "READING TRACKER API")

class BookCreate(BaseModel):
    title: str
    author: str
    total_pages: int = Field(gt = 0, description="The total_pages must be greater than zero")

books = []
unique_id = 0

@app.get("/")
def index():
    return {"message": "READING TRACKER API"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/books")
def get_books(db: Session = Depends(get_db)):
    books = db.scalars(select(models.Book)).all()
    return books 

@app.get("/books/{book_id}")
def get_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book
    else:
        raise HTTPException(
            status_code = 404,
            detail="This book doesn't exist"
        )

@app.post("/books")
def create_book(book: BookCreate):
    global unique_id
    unique_id += 1
    book_data = book.model_dump() #!! Дозволяє перетворити екземпляр Pydantic-моделі на звичайний Python-словник.
    book_data["id"] = unique_id
    books.append(book_data)
    return book_data

@app.put("/books/{book_id}")
def update_book(book_id: int, book: BookCreate):
    book_data = book.model_dump()
    for existing_book in books:
        if existing_book["id"] == book_id:
            existing_book["title"] = book_data["title"]
            existing_book["author"] = book_data["author"]
            existing_book["total_pages"] = book_data["total_pages"]
            return existing_book
    else:
        raise HTTPException(
            status_code = 404,
            detail="This book doesn't exist"
        )

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            books.remove(book)
            return "Book has been deleted"
    else:
        raise HTTPException(
            status_code = 404,
            detail="This book doesn't exist"
        )
