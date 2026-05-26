from typing import Optional
from pydantic import BaseModel

class LocationBase(BaseModel):
    name: str
    latitude: float
    longitude: float
    label: Optional[str] = None

class LocationCreate(LocationBase):
    pass