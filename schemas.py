from pydantic import BaseModel, Field
from pydantic import EmailStr

class BookCreate(BaseModel):
    title: str
    author: str
    total_pages: int = Field(gt = 0, 
                             description="""The total_pages must be 
                             greater than zero""")
    description: str | None = Field(default=None)

class BookUpdate(BaseModel):
    #!!! Можна передати null або {}
    title: str | None = Field(default=None, min_length=1)
    author: str | None = Field(default=None, min_length=1)
    total_pages: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None)
    
class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    total_pages: int
    description: str | None = None

    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr 

    model_config = {"from_attributes": True}

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str