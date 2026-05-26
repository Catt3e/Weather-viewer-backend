from fastapi import APIRouter, Depends, Response, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user import LoginRequest, RegisterRequest
from app.services.auth_services import auth_login, auth_logout, auth_register, auth_refresh

from app.core.exception import error_exception_handler
from app.core.app_status import app_status

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login")
async def login(response: Response, login_data: LoginRequest, db: Session = Depends(get_db)):
    return await auth_login(response, login_data, db)

@router.post("/logout")
async def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    return await auth_logout(request, response, db)

@router.post("/register")
async def register(response: Response, user_data: RegisterRequest, db: Session = Depends(get_db)):
    return await auth_register(response, user_data, db)

@router.post("/refresh")
async def refresh_token(request: Request, response: Response, db: Session = Depends(get_db)):
    token = request.cookies.get("refresh_token")
    if not token:
        raise error_exception_handler(app_status=app_status.ERROR_401_INVALID_TOKEN)
    return await auth_refresh(token, response, db)
