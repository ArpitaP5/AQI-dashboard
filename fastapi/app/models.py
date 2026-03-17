"""
ORM models for users, auth_tokens, and city_defaults tables.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float,
)
from sqlalchemy.orm import relationship
from app.db_config import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationship to tokens
    tokens = relationship("AuthToken", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', is_admin={self.is_admin})>"


class AuthToken(Base):
    __tablename__ = "auth_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token = Column(Text, unique=True, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # relationship back to user
    user = relationship("User", back_populates="tokens")

    def __repr__(self):
        return f"<AuthToken(id={self.id}, user_id={self.user_id})>"


class CityDefault(Base):
    __tablename__ = "city_defaults"

    id = Column(Integer, primary_key=True, index=True)
    city_name = Column(String(100), unique=True, nullable=False, index=True)
    city_code = Column(Integer, unique=True, nullable=False, index=True)
    aqi_lag_24h = Column(Float, nullable=False)
    aqi_lag_168h = Column(Float, nullable=False)
    aqi_lag_8760h = Column(Float, nullable=False)
    aqi_lag_17520h = Column(Float, nullable=False)
    aqi_roll_mean_24h = Column(Float, nullable=False)
    aqi_roll_std_24h = Column(Float, nullable=False)
    aqi_roll_mean_168h = Column(Float, nullable=False)
    aqi_roll_std_168h = Column(Float, nullable=False)
    aqi_roll_mean_720h = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<CityDefault(id={self.id}, city_name='{self.city_name}')>"

        
