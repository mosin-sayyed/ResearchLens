from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Annotated


class UserSignup(BaseModel):
    username:str=Field(...,min_length=3,max_length=50)
    email:Annotated[EmailStr,Field(...,description="Email of the user")]
    password=Annotated[str,Field(...,min_length=8,max_length=50)]

class UserLogin(BaseModel):
    username:str
    password:str 

class UserOut(BaseModel):
    id:int
    username:str
    email:EmailStr

    class config:
        from_attributes=True

class Token(BaseModel):
    access_token:str
    token_type:str = "bearer"