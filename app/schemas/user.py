from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    first_name: str
    last_name: str
    hashed_password: str
    birthdate: Optional[str] = None

class LoginRequest(BaseModel):
    username: Optional[str] = "null"
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    first_name: str
    last_name: str
    password: str
    birthdate: Optional[str] = None

class token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    first_name: str
    last_name: str
    birthdate: Optional[str] = None

    class Config:
        orm_mode = True