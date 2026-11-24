from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import Base, engine, get_db
from models import Book
from schemas import BookCreate, BookResponse
from handle_error import get_object_from_db_or_404

Base.metadata.create_all(bind=engine)

app = FastAPI(title = "READING TRACKER API")

@app.get("/")
def index():
    return {"message": "READING TRACKER API"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/books", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):
    books = db.scalars(select(Book)).all()
    return books 

@app.get("/books/{book_id}", response_model = BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = get_object_from_db_or_404(db, Book, book_id)
    return book

@app.post("/books", response_model = BookResponse)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    new_book = Book(**book.model_dump())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book
    
@app.put("/books/{book_id}", response_model = BookResponse)
def update_book(book_id: int, book: BookCreate, db: Session = Depends(get_db)):
    book_from_db = get_object_from_db_or_404(db, Book, book_id)

    book_data = book.model_dump()
    for key, value in book_data.items():
        setattr(book_from_db, key, value)

    db.commit()
    db.refresh(book_from_db)

    return book_from_db

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book_from_db = get_object_from_db_or_404(db, Book, book_id)

    db.delete(book_from_db)
    db.commit()
    return {"message": "The book was successfuly deleted!"}