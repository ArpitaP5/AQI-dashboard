"""
Database configuration, connection, and session management.
Uses SQLAlchemy + psycopg (v3) with env vars from .env.
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

# ── Load environment variables (same pattern as model_utils) ──────────
env_type = os.environ.get("ENV_TYPE", "docker")
if env_type == "local":
    load_dotenv(".env.local")
else:
    load_dotenv(".env")

# ── Read PG config from environment ──────────────────────────────────
PG_USER = "aqi_user"
PG_PASSWORD = "password123"
PG_HOST = "localhost"
PG_PORT = "5432"
PG_DB = "aqi_db"

DATABASE_URL = (
    f"postgresql://{PG_USER}:{PG_PASSWORD}@{PG_HOST}:{PG_PORT}/{PG_DB}"
)

# ── SQLAlchemy engine & session factory ──────────────────────────────
engine = create_engine(
    DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,  # verify connections before checkout
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ── Declarative base for ORM models ─────────────────────────────────
Base = declarative_base()


# ── FastAPI dependency – yields a DB session per request ─────────────
def get_db():
    """Yield a SQLAlchemy session and ensure it is closed after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Utility: create all tables (call once at startup if needed) ──────
def init_db():
    """Create tables defined on Base.metadata (idempotent)."""
    Base.metadata.create_all(bind=engine)


# ── Utility: quick connectivity check ───────────────────────────────
def check_connection() -> bool:
    """Return True if the database is reachable."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"DB connection failed: {e}")
        return False