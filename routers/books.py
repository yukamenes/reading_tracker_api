from fastapi import Depends, status, APIRouter
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import get_db
from models import Book
from schemas import BookCreate, BookResponse
from handle_error import get_object_from_db_or_404


router = APIRouter(prefix="/books")

@router.get("", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):
    books = db.scalars(select(Book)).all()
    return books 

@router.get("/{book_id}", response_model = BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = get_object_from_db_or_404(db, Book, book_id)
    return book

@router.post("", response_model = BookResponse, status_code = status.HTTP_201_CREATED)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    new_book = Book(**book.model_dump())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book
    
@router.put("/{book_id}", response_model = BookResponse)
def update_book(book_id: int, book: BookCreate, db: Session = Depends(get_db)):
    book_from_db = get_object_from_db_or_404(db, Book, book_id)

    book_data = book.model_dump()
    for key, value in book_data.items():
        setattr(book_from_db, key, value)

    db.commit()
    db.refresh(book_from_db)

    return book_from_db

@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book_from_db = get_object_from_db_or_404(db, Book, book_id)

    db.delete(book_from_db)
    db.commit()
    return {"message": "The book was successfully deleted!"}