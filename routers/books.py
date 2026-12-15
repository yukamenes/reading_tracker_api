from fastapi import Depends, status, APIRouter, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import get_db
from models import Book, User
from schemas import (BookCreate, 
                     BookUpdate, 
                     BookResponse)
from handle_error import (get_object_from_db_or_404, 
                          raise_not_found_error_404)
from security import get_current_user


router = APIRouter(prefix="/books")

@router.get("", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db), 
              skip: int = Query(default=0, ge = 0),
              limit: int = Query(default=10, ge = 1, le = 100),
              current_user: User = Depends(get_current_user)):
    books = db.scalars(select(Book).where(
        Book.user_id == current_user.id).order_by(Book.id).offset(skip).limit(limit)
        ).all()
    return books 

@router.get("/{book_id}", response_model = BookResponse)
def get_book(book_id: int, 
             db: Session = Depends(get_db),
             current_user: User = Depends(get_current_user)):
    book = get_object_from_db_or_404(db, Book, book_id)
    if book.user_id != current_user.id:
        raise_not_found_error_404()

    return book

@router.post("", response_model = BookResponse, status_code = status.HTTP_201_CREATED)
def create_book(book: BookCreate, 
                db: Session = Depends(get_db), 
                current_user: User = Depends(get_current_user)):
    new_book = Book(**book.model_dump(),
                    user_id = current_user.id)
    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book
    
@router.put("/{book_id}", response_model = BookResponse)
def update_book(book_id: int, 
                book: BookCreate, 
                db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    book_from_db = get_object_from_db_or_404(db, Book, book_id)

    if book_from_db.user_id != current_user.id:
        raise_not_found_error_404()

    book_data = book.model_dump()
    for key, value in book_data.items():
        setattr(book_from_db, key, value)

    db.commit()
    db.refresh(book_from_db)

    return book_from_db

@router.patch("/{book_id}", response_model = BookResponse)
def patch_book(book_id: int, 
                book: BookUpdate, 
                db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    book_from_db = get_object_from_db_or_404(db, Book, book_id)
    
    if book_from_db.user_id != current_user.id:
        raise_not_found_error_404()

    book_data = book.model_dump(exclude_unset=True)
    for key, value in book_data.items():
        setattr(book_from_db, key, value)

    db.commit()
    db.refresh(book_from_db)

    return book_from_db

@router.delete("/{book_id}")
def delete_book(book_id: int, 
                db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    book_from_db = get_object_from_db_or_404(db, Book, book_id)

    if book_from_db.user_id != current_user.id:
            raise_not_found_error_404()

    db.delete(book_from_db)
    db.commit()
    return {"message": "The book was successfully deleted!"}