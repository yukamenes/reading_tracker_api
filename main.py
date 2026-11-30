from fastapi import FastAPI
from database import Base, engine

from routers.books import router as books_router
from routers.users import router as users_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title = "READING TRACKER API")

@app.get("/")
def index():
    return {"message": "READING TRACKER API"}

@app.get("/health")
def health():
    return {"status": "healthy"}

app.include_router(books_router)
app.include_router(users_router)