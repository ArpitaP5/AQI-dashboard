"""
City defaults CRUD router – admin-only write operations, public read.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db_config import get_db
from app.models import User, CityDefault
from app.schemas import CityDefaultCreate, CityDefaultUpdate, CityDefaultResponse
from app.auth_routes import get_current_user

router = APIRouter(prefix="/cities", tags=["cities"])


# ── Dependency: require admin role ───────────────────────────────────
def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Raise 403 if the authenticated user is not an admin."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user


# ── GET /cities/defaults – public, no auth ───────────────────────────
@router.get("/defaults", response_model=List[CityDefaultResponse])
def get_all_city_defaults(db: Session = Depends(get_db)):
    """Return all city AQI defaults (public endpoint)."""
    cities = db.query(CityDefault).order_by(CityDefault.city_name).all()
    print(f"Retrieved {len(cities)} cities and cities: {cities}")
    return cities


# ── GET /cities/defaults/{city_name} – public ───────────────────────
@router.get("/defaults/{city_name}", response_model=CityDefaultResponse)
def get_city_default(city_name: str, db: Session = Depends(get_db)):
    """Return AQI defaults for a specific city."""
    city = db.query(CityDefault).filter(CityDefault.city_name == city_name).first()
    if city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"City '{city_name}' not found")
    return city


# ── POST /cities/defaults – admin only ──────────────────────────────
@router.post("/defaults", response_model=CityDefaultResponse, status_code=status.HTTP_201_CREATED)
def create_city_default(
    payload: CityDefaultCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Add a new city with AQI defaults (admin only)."""
    existing = db.query(CityDefault).filter(CityDefault.city_name == payload.city_name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"City '{payload.city_name}' already exists")

    city = CityDefault(**payload.model_dump())
    db.add(city)
    db.commit()
    db.refresh(city)
    return city


# ── PUT /cities/defaults/{city_name} – admin only ───────────────────
@router.put("/defaults/{city_name}", response_model=CityDefaultResponse)
def update_city_default(
    city_name: str,
    payload: CityDefaultUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Update AQI defaults for an existing city (admin only)."""
    city = db.query(CityDefault).filter(CityDefault.city_name == city_name).first()
    if city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"City '{city_name}' not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(city, field, value)

    db.commit()
    db.refresh(city)
    return city


# ── DELETE /cities/defaults/{city_name} – admin only ────────────────
@router.delete("/defaults/{city_name}")
def delete_city_default(
    city_name: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Delete a city's AQI defaults (admin only)."""
    city = db.query(CityDefault).filter(CityDefault.city_name == city_name).first()
    if city is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"City '{city_name}' not found")

    db.delete(city)
    db.commit()
    return {"detail": f"City '{city_name}' deleted successfully"}
