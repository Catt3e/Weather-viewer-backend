from typing import Annotated
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.core.database import init_db, get_db

from app.api.v1.endpoints import auth

app = FastAPI()
app.include_router(auth.router)

db_dependency = Annotated[Session, Depends(get_db)]
init_db()

@app.get("/")
async def root():
    return {"message": "Welcome to the Weather Viewer API!"}