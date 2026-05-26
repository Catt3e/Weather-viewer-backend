from http.client import HTTPException

from fastapi import Response, Request

from app.core.exception import error_exception_handler
from app.core.app_status import app_status

from app.models.refresh_token import RefreshToken
from app.schemas.user import LoginRequest, RegisterRequest
from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.security import *

async def auth_login(response: Response, user_data: LoginRequest, db: Session):
    try:
        # Check if user exists by email or username
        user = validate_credentials(user_data, db)
        if not user:
            raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="Invalid email/username or password")
        
        # Create access and refresh tokens
        access_token = create_access_token({'sub': str(user.id)})
        refresh_token = create_refresh_token({'sub': str(user.id)})

        # Store refresh token in the database
        refresh_token_record = db.query(RefreshToken).filter(RefreshToken.user_id == user.id).first()
        if not refresh_token_record:
            refresh_token_record = RefreshToken(
                user_id=user.id, 
                token=refresh_token,
                expire_at=datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES),
                revoked=False
                )
            db.add(refresh_token_record)
        else:
            refresh_token_record.token = refresh_token
            refresh_token_record.expire_at = datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
        db.commit()

        # Set Refresh token in HTTP-only cookie
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,   # For development only. Set to True in production.
            samesite="strict"
        )

    except HTTPException:
        raise

    except Exception as e:
        message = "Authentication failed: " + str(e)
        raise error_exception_handler(app_status=app_status.ERROR_500_INTERNAL_SERVER_ERROR, details=message)
    return {"access_token": access_token, "token_type": "bearer"}

async def auth_logout(request: Request, response: Response, db: Session):
    refresh_token = request.cookies.get("refresh_token")
    refresh_token_record = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if refresh_token_record and not refresh_token_record.revoked:
        refresh_token_record.revoked = True
        db.commit()

    response.delete_cookie(key="refresh_token")
    return {"message": "Successfully logged out"}

async def auth_register(response: Response, user_data: RegisterRequest, db: Session):
    try:
        user = get_user_by_email(user_data.email, db) or get_user_by_username(user_data.username, db)
        if user:
            raise error_exception_handler(app_status=app_status.ERROR_400_BAD_REQUEST, details="Email or username already exists")
        message = verify_user_data(user_data)
        if message:
            raise error_exception_handler(app_status=app_status.ERROR_400_BAD_REQUEST, details=message)

        hashed_password = get_password_hash(user_data.password)

        new_user = User(
            username=user_data.username,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            email=user_data.email,
            hashed_password=hashed_password,
            birthdate=str(user_data.birthdate) if user_data.birthdate else None,
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        access_token = create_access_token({'sub': str(new_user.id)})
        refresh_token = create_refresh_token({'sub': str(new_user.id)})
        refresh_token_record = RefreshToken(
            user_id=new_user.id, 
            token=refresh_token,
            expire_at=datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES),
            revoked=False
        )
        db.add(refresh_token_record)
        db.commit()

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,   # For development only. Set to True in production.
            samesite="strict"
        )
    except HTTPException:
        raise
    except Exception as e:
        message = "Registration failed: " + str(e)
        raise error_exception_handler(app_status=app_status.ERROR_500_INTERNAL_SERVER_ERROR, details=message)
    
    return {"access_token": access_token, "token_type": "bearer"}

def get_current_user(token: str, db: Session):
    payload = verify_access_token(token)
    if not payload:
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    return db.query(User).filter(User.id == user_id).first()

async def auth_refresh(token: str, response: Response, db: Session):
    payload = verify_refresh_token(token)
    if not payload:
        raise error_exception_handler(app_status=app_status.ERROR_401_INVALID_TOKEN, details="Invalid refresh token")
    
    stored_token = db.query(RefreshToken).filter(
        RefreshToken.token == token, 
        RefreshToken.revoked == False
        ).first()
    if not stored_token or stored_token.expire_at < datetime.utcnow():
        raise error_exception_handler(app_status=app_status.ERROR_401_INVALID_TOKEN, details="Refresh token expired or revoked")
    
    new_access_token = create_access_token({'sub': str(stored_token.user_id)})
    new_refresh_token = create_refresh_token({'sub': str(stored_token.user_id)})

    stored_token.revoked = True
    
    db.add(RefreshToken(
        token = new_refresh_token,
        user_id = stored_token.user_id,
        expire_at = datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    ))
    db.commit()

    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=False,   # For development only. Set to True in production.
        samesite="strict",
        max_age=settings.REFRESH_TOKEN_EXPIRE_MINUTES * 60
    )
    return {"access_token": new_access_token, "token_type": "bearer"}