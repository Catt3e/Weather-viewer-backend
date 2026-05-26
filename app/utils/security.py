from datetime import timedelta, datetime

from sympy import re
from app.core.config import *
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer, HTTPAuthorizationCredentials
from app.schemas import *
from sqlalchemy.orm import Session
from app.models.user import User
from app.core.exception import error_exception_handler
from app.core.app_status import app_status

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    if len(password.encode("utf-8")) > 72:
        return "Password must be shorter than 72 bytes"
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_access_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") != "access":
            raise JWTError("Invalid token type")
        return payload
    except JWTError:
        return None
    
def verify_refresh_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") != "refresh":
            raise JWTError("Invalid token type")
        return payload
    except JWTError:
        return None

def validate_credentials(user: LoginRequest, db: Session):
    db_user = get_user_by_email(user.email, db) or get_user_by_username(user.username, db)
    if not db_user:
        return False
    if not verify_password(user.password, db_user.hashed_password):
        return False
    return db_user

def get_user_by_email(email: str, db: Session):
    try:
        return db.query(User).filter(User.email == email).first()
    except Exception as e:
        return None
    
def get_user_by_username(username: str, db: Session):
    try:
        return db.query(User).filter(User.username == username).first()
    except Exception as e:
        return None
    
def verify_user_data(user: RegisterRequest):
    if (
        not user.email 
        or not user.username 
        or not user.first_name 
        or not user.last_name 
        or not user.password
    ):
        return "Invalid creadentials: Missing required fields"
    
    # Email is set as EmailStr in the schema, so it will be validated by Pydantic. No need to check format here.
    
    if user.birthdate:
        try:
            datetime.strptime(user.birthdate, "%Y-%m-%d")
        except ValueError:
            return "Invalid credentials: Birthdate must be in YYYY-MM-DD format"
    return None
    
def get_current_user(credentials: HTTPAuthorizationCredentials, db: Session):
    if not credentials or not credentials.credentials:
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="Missing or invalid credentials")
    token = credentials.credentials

    payload = verify_access_token(token)
    if not payload:
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="Invalid or expired token")
    
    user_id = payload.get("sub")
    if not user_id:
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="Invalid token payload")
    
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="User not found")
    
    return db_user