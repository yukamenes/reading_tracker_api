from pydantic import BaseModel, Field

class BookCreate(BaseModel):
    title: str
    author: str
    total_pages: int = Field(gt = 0, 
                             description="""The total_pages must be 
                             greater than zero""")
    
    

class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    total_pages: int

    model_config = {"from_attributes": True}