from typing import Annotated
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import session

from app.core.database import init_db, get_db

app = FastAPI()

db_dependency = Annotated[session, Depends(get_db)]
init_db()

@app.get("/")
async def root():
    return {"message": "Welcome to the Weather Viewer API!"}