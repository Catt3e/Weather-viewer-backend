from fastapi import Response

from app.core.exception import error_exception_handler
from app.core.app_status import app_status

from app.models.refresh_token import RefreshToken
from app.schemas.user import LoginRequest, UserCreate
from sqlalchemy.orm import Session
from app.models.user import User
from app.utils.security import *

from app.utils import get_password_hash, verify_password, create_access_token, create_refresh_token

def authenticate_user(response: Response, user_data: LoginRequest, db: Session):
    try:
        # Check if user exists by email or username
        user = validate_credentials(user_data, db)
        if not user:
            raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATION_FAILED, details="Invalid credentials")
        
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

    except Exception as e:
        message = "Authentication failed: " + str(e)
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATION_FAILED, details=message)
    return {"access_token": access_token, "token_type": "bearer"}

def logout():
    # Implement logout logic here
    pass

def register(user_data: UserCreate, db: Session):
    # Implement user registration logic here
    pass

def get_current_user(token: str, db: Session):
    # Implement logic to get the current user based on the provided token
    pass