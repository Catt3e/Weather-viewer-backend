from fastapi import HTTPException
from app.core.app_status import app_status

def error_exception_handler(app_status: app_status, **kwargs):
    return HTTPException(
        status_code=app_status.code, 
        detail={
            "name": app_status.name,
            "details": app_status.description,
            **kwargs
        }
    )