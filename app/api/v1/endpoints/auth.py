from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user import LoginRequest, UserCreate
from app.services.auth_services import authenticate_user, logout, register

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login")
async def login(response: Response, login_data: LoginRequest, db: Session = Depends(get_db)):
    return await authenticate_user(response, login_data, db)

@router.post("/logout")
async def logout():
    return await logout()

@router.post("/register")
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    return await register(user_data, db)