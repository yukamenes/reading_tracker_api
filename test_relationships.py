from database import *
from models import User, Book

db = SessionLocal()

try:
    user = User(
        username = "yulia",
        email = "menes@gmail.com",
        password_hash = "fsdfsdfdjnnmbvmdshfj"
    )

    # db.add(user)
    # db.commit()
    # db.refresh(user)

    book = Book(
        title = "1984",
        author = "Orwell",
        total_pages = 300,
        user_id = 1
    )

    # db.add(book)
    # db.commit()
    # db.refresh(book)

    user_from_db = db.get(User, 1)
    if user_from_db is not None:
        print(user_from_db.username)
        print(user_from_db.books) #! debugging
        for book in user_from_db.books:
            print(f"{book.title} - {book.user.username}")

finally:
    db.close()