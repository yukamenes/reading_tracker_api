from fastapi.testclient import TestClient
from main import app

import pytest
import models
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, get_db

DATABASE_URL = "sqlite:///./test_reading_tracker.db"


testing_engine = create_engine(
    url = DATABASE_URL,
    connect_args = {"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(
    autocommit = False,
    autoflush = False,
    bind = testing_engine
)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    Base.metadata.drop_all(bind=testing_engine) #!!! Видаляємо всі таблиці з БД
    Base.metadata.create_all(bind=testing_engine) #!!! Свторюємо знову

    with TestClient(app) as test_client:
        yield test_client

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "READING TRACKER API"}

def test_register_user(client):
    user_data = {
        "username": "test_user",
        "email": "test@example.com",
        "password": "test_password123"
    }

    response = client.post("/users/register", json = user_data)
    assert response.status_code == 201

    response_data = response.json()

    assert response_data["username"] == user_data["username"]
    assert response_data["email"] == user_data["email"]
    assert "password" not in response_data

def test_login_user(client):
    user_data = {
        "username": "login_user",
        "email": "login@example.com",
        "password": "login_password123"
    }

    client.post("/users/register", json = user_data)
    login_data = {
        "email": user_data["email"],
        "password": user_data["password"]
    }

    response = client.post("/users/login", json = login_data)

    assert response.status_code == 200

    response_data = response.json()

    assert "access_token" in response_data
    assert response_data["token_type"] == "bearer"

    access_token = response_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    book_response = client.get("/books", headers = headers)

    assert book_response.status_code == 200

def test_create_book(client):
    user_data = {
            "username": "login_user",
            "email": "login@example.com",
            "password": "login_password123"
        }
    
    client.post("/users/register", json = user_data)

    login_data = {
        "email": user_data["email"],
        "password": user_data["password"]
    }

    response = client.post("/users/login", json = login_data)

    assert response.status_code == 200

    response_data = response.json()
    
    assert "access_token" in response_data
    assert response_data["token_type"] == "bearer"

    access_token = response_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    book_data = {
        "title": "1984",
        "author": "George Orwell",
        "total_pages": 300,
    }

    book_response = client.post("/books", json = book_data, headers = headers)

    book_info = book_response.json()

    assert book_response.status_code == 201
    assert "id" in book_info
    assert book_info["title"] == book_data["title"]
    assert book_info["author"] == book_data["author"]
    assert book_info["total_pages"] == book_data["total_pages"]

def test_get_books(client):
    #! Реєстрація
    user_data = {
            "username": "login_user",
            "email": "login@example.com",
            "password": "login_password123"
        }
    
    client.post("/users/register", json = user_data)

    #! Вхід

    login_data = {
        "email": user_data["email"],
        "password": user_data["password"]
    }

    response = client.post("/users/login", json = login_data)

    assert response.status_code == 200

    response_data = response.json()
    
    assert "access_token" in response_data
    assert response_data["token_type"] == "bearer"

    #! Отримання токену

    access_token = response_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    #! Створення книги

    book_data = {
        "title": "1984",
        "author": "George Orwell",
        "total_pages": 300,
    }

    book_response = client.post("/books", json = book_data, headers = headers)

    book_info = book_response.json()

    assert book_response.status_code == 201
    assert "id" in book_info
    assert book_info["title"] == book_data["title"]
    assert book_info["author"] == book_data["author"]
    assert book_info["total_pages"] == book_data["total_pages"]

    #! Отримання книг користувача

    book_response = client.get("/books", headers = headers)

    assert book_response.status_code == 200

    books = book_response.json()

    assert isinstance(books, list)

    assert len(books) == 1

    assert "id" in books[0]
    assert books[0]["title"] == book_data["title"]
    assert books[0]["author"] == book_data["author"]
    assert books[0]["total_pages"] == book_data["total_pages"]

def test_get_only_own_books(client):
    #!! Реєстрація обох користувачів
    user_data_1 = {
                "username": "login_user1",
                "email": "login1@example.com",
                "password": "login1_password123"
            }
        
    client.post("/users/register", json = user_data_1)

    user_data_2 = {
                    "username": "login_user2",
                    "email": "login2@example.com",
                    "password": "login2_password123"
                }
            
    client.post("/users/register", json = user_data_2)

    #!! Вхід в систему

    login_user_1 = {
            "email": user_data_1["email"],
            "password": user_data_1["password"]
        }
    
    response_from_first = client.post("/users/login", json = login_user_1)

    assert response_from_first.status_code == 200

    response_data_from_first = response_from_first.json()
    
    assert "access_token" in response_data_from_first
    assert response_data_from_first["token_type"] == "bearer"

    #! Отримання токену

    access_token_first = response_data_from_first["access_token"]

    headers_for_first = {
        "Authorization": f"Bearer {access_token_first}"
    }

    login_user_2 = {
                "email": user_data_2["email"],
                "password": user_data_2["password"]
            }
        
    response_from_second = client.post("/users/login", json = login_user_2)

    assert response_from_second.status_code == 200

    response_data_from_second = response_from_second.json()
    
    assert "access_token" in response_data_from_second
    assert response_data_from_second["token_type"] == "bearer"

    #! Отримання токену

    access_token_second = response_data_from_second["access_token"]

    headers_for_second = {
        "Authorization": f"Bearer {access_token_second}"
    }

    #!! Створення книг

    book_data_1 = {
            "title": "1984",
            "author": "George Orwell",
            "total_pages": 300,
        }
    
    book_response_1 = client.post("/books", json = book_data_1, headers = headers_for_first)

    book_info_1 = book_response_1.json()

    assert book_response_1.status_code == 201
    assert "id" in book_info_1
    assert book_info_1["title"] == book_data_1["title"]
    assert book_info_1["author"] == book_data_1["author"]
    assert book_info_1["total_pages"] == book_data_1["total_pages"]


    book_data_2 = {
                "title": "Dune",
                "author": "Frank Herbert",
                "total_pages": 400,
            }
    
    book_response_2 = client.post("/books", json = book_data_2, headers = headers_for_second)

    book_info_2 = book_response_2.json()

    assert book_response_2.status_code == 201
    assert "id" in book_info_2
    assert book_info_2["title"] == book_data_2["title"]
    assert book_info_2["author"] == book_data_2["author"]
    assert book_info_2["total_pages"] == book_data_2["total_pages"]

    #!!! Отримання книг першого користувача


    book_response = client.get("/books", headers = headers_for_first)
    
    assert book_response.status_code == 200

    books = book_response.json()

    assert isinstance(books, list)

    assert len(books) == 1

    assert "id" in books[0]
    assert books[0]["title"] == book_data_1["title"]
    assert books[0]["author"] == book_data_1["author"]
    assert books[0]["total_pages"] == book_data_1["total_pages"]

def test_get_other_users_book(client):
    #!! Реєстрація обох користувачів
    user_data_1 = {
                "username": "login_user1",
                "email": "login1@example.com",
                "password": "login1_password123"
            }
        
    client.post("/users/register", json = user_data_1)

    user_data_2 = {
                    "username": "login_user2",
                    "email": "login2@example.com",
                    "password": "login2_password123"
                }
            
    client.post("/users/register", json = user_data_2)

    #!! Вхід в систему

    login_user_1 = {
            "email": user_data_1["email"],
            "password": user_data_1["password"]
        }
    
    response_from_first = client.post("/users/login", json = login_user_1)

    assert response_from_first.status_code == 200

    response_data_from_first = response_from_first.json()
    
    assert "access_token" in response_data_from_first
    assert response_data_from_first["token_type"] == "bearer"

    #! Отримання токену

    access_token_first = response_data_from_first["access_token"]

    headers_for_first = {
        "Authorization": f"Bearer {access_token_first}"
    }

    login_user_2 = {
                "email": user_data_2["email"],
                "password": user_data_2["password"]
            }
        
    response_from_second = client.post("/users/login", json = login_user_2)

    assert response_from_second.status_code == 200

    response_data_from_second = response_from_second.json()
    
    assert "access_token" in response_data_from_second
    assert response_data_from_second["token_type"] == "bearer"

    #! Отримання токену

    access_token_second = response_data_from_second["access_token"]

    headers_for_second = {
        "Authorization": f"Bearer {access_token_second}"
    }

    #!! Створення книг

    book_data_1 = {
            "title": "1984",
            "author": "George Orwell",
            "total_pages": 300,
        }
    
    book_response_1 = client.post("/books", json = book_data_1, headers = headers_for_first)

    book_info_1 = book_response_1.json()

    assert book_response_1.status_code == 201
    assert "id" in book_info_1
    assert book_info_1["title"] == book_data_1["title"]
    assert book_info_1["author"] == book_data_1["author"]
    assert book_info_1["total_pages"] == book_data_1["total_pages"]

    get_other_book = client.get(f'/books/{ book_info_1["id"]}', headers = headers_for_second)
    assert get_other_book.status_code == 404

def test_patch_other_users_book(client):
    #!! Реєстрація обох користувачів
    user_data_1 = {
                "username": "login_user1",
                "email": "login1@example.com",
                "password": "login1_password123"
            }
        
    client.post("/users/register", json = user_data_1)

    user_data_2 = {
                    "username": "login_user2",
                    "email": "login2@example.com",
                    "password": "login2_password123"
                }
            
    client.post("/users/register", json = user_data_2)

    #!! Вхід в систему

    login_user_1 = {
            "email": user_data_1["email"],
            "password": user_data_1["password"]
        }
    
    response_from_first = client.post("/users/login", json = login_user_1)

    assert response_from_first.status_code == 200

    response_data_from_first = response_from_first.json()
    
    assert "access_token" in response_data_from_first
    assert response_data_from_first["token_type"] == "bearer"

    #! Отримання токену

    access_token_first = response_data_from_first["access_token"]

    headers_for_first = {
        "Authorization": f"Bearer {access_token_first}"
    }

    login_user_2 = {
                "email": user_data_2["email"],
                "password": user_data_2["password"]
            }
        
    response_from_second = client.post("/users/login", json = login_user_2)

    assert response_from_second.status_code == 200

    response_data_from_second = response_from_second.json()
    
    assert "access_token" in response_data_from_second
    assert response_data_from_second["token_type"] == "bearer"

    #! Отримання токену

    access_token_second = response_data_from_second["access_token"]

    headers_for_second = {
        "Authorization": f"Bearer {access_token_second}"
    }

    #!! Створення книг

    book_data_1 = {
            "title": "1984",
            "author": "George Orwell",
            "total_pages": 300,
        }
    
    book_response_1 = client.post("/books", json = book_data_1, headers = headers_for_first)

    book_info_1 = book_response_1.json()

    assert book_response_1.status_code == 201
    assert "id" in book_info_1
    assert book_info_1["title"] == book_data_1["title"]
    assert book_info_1["author"] == book_data_1["author"]
    assert book_info_1["total_pages"] == book_data_1["total_pages"]

    new_book_data = {
            "title": "1985"
        }

    patch_book = client.patch(f'/books/{book_info_1["id"]}', json = new_book_data, headers = headers_for_second)
    assert patch_book.status_code == 404
    book_after_patch = client.get(
        f'/books/{book_info_1["id"]}',
        headers=headers_for_first
    )
    assert book_after_patch.status_code == 200
    assert book_after_patch.json()["title"] == book_data_1["title"]

def test_delete_other_users_book(client):
    user_data_1 = {
                    "username": "login_user1",
                    "email": "login1@example.com",
                    "password": "login1_password123"
                }
            
    client.post("/users/register", json = user_data_1)

    user_data_2 = {
                    "username": "login_user2",
                    "email": "login2@example.com",
                    "password": "login2_password123"
                }
            
    client.post("/users/register", json = user_data_2)

    #!! Вхід в систему

    login_user_1 = {
            "email": user_data_1["email"],
            "password": user_data_1["password"]
        }
    
    response_from_first = client.post("/users/login", json = login_user_1)

    assert response_from_first.status_code == 200

    response_data_from_first = response_from_first.json()
    
    assert "access_token" in response_data_from_first
    assert response_data_from_first["token_type"] == "bearer"

    #! Отримання токену

    access_token_first = response_data_from_first["access_token"]

    headers_for_first = {
        "Authorization": f"Bearer {access_token_first}"
    }

    login_user_2 = {
                "email": user_data_2["email"],
                "password": user_data_2["password"]
            }
        
    response_from_second = client.post("/users/login", json = login_user_2)

    assert response_from_second.status_code == 200

    response_data_from_second = response_from_second.json()
    
    assert "access_token" in response_data_from_second
    assert response_data_from_second["token_type"] == "bearer"

    #! Отримання токену

    access_token_second = response_data_from_second["access_token"]

    headers_for_second = {
        "Authorization": f"Bearer {access_token_second}"
    }

    #!! Створення книг

    book_data_1 = {
            "title": "1984",
            "author": "George Orwell",
            "total_pages": 300,
        }
    
    book_response_1 = client.post("/books", json = book_data_1, headers = headers_for_first)

    book_info_1 = book_response_1.json()

    assert book_response_1.status_code == 201
    assert "id" in book_info_1
    assert book_info_1["title"] == book_data_1["title"]
    assert book_info_1["author"] == book_data_1["author"]
    assert book_info_1["total_pages"] == book_data_1["total_pages"]

    delete_book = client.delete(f'/books/{book_info_1["id"]}', headers = headers_for_second)
    assert delete_book.status_code == 404

    book_after_delete_attempt = client.get(
            f'/books/{book_info_1["id"]}',
            headers=headers_for_first
        )
    assert book_after_delete_attempt.status_code == 200
    assert book_after_delete_attempt.json()["title"] == book_data_1["title"]

def test_failure_authorization(client):
    response = client.get("/books")

    assert response.status_code == 401
    
    


