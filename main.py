from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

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
def get_books():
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


