from app.core.exception import error_exception_handler
from app.core.app_status import app_status

from app.services.location_services import *
from app.utils import security
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials

from app.core.database import get_db
from app.schemas.location import LocationCreate

router = APIRouter(prefix="/api/v1/saved", tags=["saved"])

@router.get("/")
async def get_saved_locations(credentials: HTTPAuthorizationCredentials, db: Session = Depends(get_db)):
    user = security.get_current_user(credentials, db)
    if not user:
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="User not found")

    saved_locations = get_all_saved_locations(user_id=user.id, db=db)
    return {"saved_locations": saved_locations}

@router.post("/")
async def save_location(location_data: LocationCreate, credentials: HTTPAuthorizationCredentials, db: Session = Depends(get_db)):
    user = security.get_current_user(credentials, db)
    if not user:
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="User not found")
    try:
        message = await save_new_location(location_data=location_data, user_id=user.id, db=db)
    except Exception as e:
        raise error_exception_handler(app_status=app_status.ERROR_500_INTERNAL_SERVER_ERROR, details=str(e))
    return {"message": message}

@router.delete("/{location_id}")
async def delete_location(location_id: int, credentials: HTTPAuthorizationCredentials, db: Session = Depends(get_db)):
    user = security.get_current_user(credentials, db)
    if not user:
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="User not found")
    try:
        message = await delete_saved_location(location_id=location_id, db=db)
    except Exception as e:
        raise error_exception_handler(app_status=app_status.ERROR_500_INTERNAL_SERVER_ERROR, details=str(e))
    return {"message": message}

@router.post("/{location_id}/pinned")
async def pin_location(location_id: int, credentials: HTTPAuthorizationCredentials, db: Session = Depends(get_db)):
    user = security.get_current_user(credentials, db)
    if not user:
        raise error_exception_handler(app_status=app_status.ERROR_401_AUTHENTICATED_FAILED, details="User not found")
    try:
        message = await update_pinned_status(location_id=location_id, db=db)
    except Exception as e:
        raise error_exception_handler(app_status=app_status.ERROR_500_INTERNAL_SERVER_ERROR, details=str(e))
    return {"message": message}