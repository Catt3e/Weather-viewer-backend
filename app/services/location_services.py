from sqlalchemy.orm import Session

from app.schemas.location import LocationCreate
from app.models.saved_location import SavedLocation


def get_all_saved_locations(user_id: str, db: Session):
    return db.query(SavedLocation).filter(SavedLocation.user_id == user_id).all()

async def save_new_location(location_data: LocationCreate, user_id: str, db: Session):
    new_location = SavedLocation(
        user_id=user_id,
        city_name=location_data.city_name,
        latitude=location_data.latitude,
        longitude=location_data.longitude,
        label=location_data.label
    )
    db.add(new_location)
    db.commit()
    db.refresh(new_location)
    return {"message": "Location saved successfully."}

async def delete_saved_location(location_id: int, db: Session):
    location = db.query(SavedLocation).filter(SavedLocation.id == location_id).first()
    if not location:
        return {"message": f"Location with ID {location_id} not found."}
    message = f"{location.city_name} deleted successfully."
    db.delete(location)
    db.commit()
    return {"message": message}

async def update_pinned_status(location_id: int, db: Session):
    location = db.query(SavedLocation).filter(SavedLocation.id == location_id).first()
    if not location:
        return {"message": f"Location with ID {location_id} not found."}
    location.pinned = not location.pinned
    message = f"{location.city_name} pinned status updated to {location.pinned}."
    db.commit()
    return {"message": message}