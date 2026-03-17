from pydantic import BaseModel, Field, EmailStr
from typing import List, Dict, Optional
from datetime import datetime

PREDICTOR_COLUMNS: List[str] = [
    "hour",
    "dayofmonth",
    "dayofweek",
    "dayofyear",
    "weekofyear",
    "month",
    "quarter",
    "year",
    "aqi_lag_24h",
    "aqi_lag_168h",
    "aqi_lag_8760h",
    "aqi_lag_17520h",
    "aqi_roll_mean_24h",
    "aqi_roll_std_24h",
    "aqi_roll_mean_168h",
    "aqi_roll_std_168h",
    "aqi_roll_mean_720h",
    "location_code",
]

class Features(BaseModel):
    hour: int = Field(..., ge=0, le=23)
    dayofmonth: int = Field(..., ge=1, le=31)
    dayofweek: int = Field(..., ge=0, le=6)
    dayofyear: int = Field(..., ge=1, le=366)
    weekofyear: int = Field(..., ge=1, le=53)
    month: int = Field(..., ge=1, le=12)
    quarter: int = Field(..., ge=1, le=4)
    year: int = Field(..., ge=2000)
    aqi_lag_24h: float
    aqi_lag_168h: float
    aqi_lag_8760h: float
    aqi_lag_17520h: float
    aqi_roll_mean_24h: float
    aqi_roll_std_24h: float
    aqi_roll_mean_168h: float
    aqi_roll_std_168h: float
    aqi_roll_mean_720h: float
    location_code: int = Field(..., ge=0)

    def to_row(self) -> Dict[str, float]:
        return {column: getattr(self, column) for column in PREDICTOR_COLUMNS}


# ── Auth schemas ─────────────────────────────────────────────────────

class UserSignup(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    is_active: bool
    is_admin: bool = False
    created_at: datetime

    class Config:
        from_attributes = True  # allows ORM → Pydantic conversion


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime
    user: UserResponse


# ── City default schemas ─────────────────────────────────────────────

class CityDefaultCreate(BaseModel):
    city_name: str = Field(..., min_length=1, max_length=100)
    city_code: int = Field(..., ge=0)
    aqi_lag_24h: float
    aqi_lag_168h: float
    aqi_lag_8760h: float
    aqi_lag_17520h: float
    aqi_roll_mean_24h: float
    aqi_roll_std_24h: float
    aqi_roll_mean_168h: float
    aqi_roll_std_168h: float
    aqi_roll_mean_720h: float


class CityDefaultUpdate(BaseModel):
    city_name: Optional[str] = Field(None, min_length=1, max_length=100)
    city_code: Optional[int] = Field(None, ge=0)
    aqi_lag_24h: Optional[float] = None
    aqi_lag_168h: Optional[float] = None
    aqi_lag_8760h: Optional[float] = None
    aqi_lag_17520h: Optional[float] = None
    aqi_roll_mean_24h: Optional[float] = None
    aqi_roll_std_24h: Optional[float] = None
    aqi_roll_mean_168h: Optional[float] = None
    aqi_roll_std_168h: Optional[float] = None
    aqi_roll_mean_720h: Optional[float] = None


class CityDefaultResponse(BaseModel):
    id: int
    city_name: str
    city_code: int
    aqi_lag_24h: float
    aqi_lag_168h: float
    aqi_lag_8760h: float
    aqi_lag_17520h: float
    aqi_roll_mean_24h: float
    aqi_roll_std_24h: float
    aqi_roll_mean_168h: float
    aqi_roll_std_168h: float
    aqi_roll_mean_720h: float

    class Config:
        from_attributes = True
