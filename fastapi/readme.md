# AQI FastAPI Backend

FastAPI backend for the AQI (Air Quality Index) prediction application with user authentication.

---

## Project Structure

```
fastapi/
├── .env                  # Environment variables (DB, model paths)
├── requirements.txt      # Python dependencies
├── app/
│   ├── main.py           # FastAPI app, startup, route registration
│   ├── db_config.py      # Database configuration, engine, session
│   ├── models.py         # SQLAlchemy ORM models (User, AuthToken)
│   ├── schemas.py        # Pydantic request/response schemas
│   ├── auth_utils.py     # Password hashing, JWT creation & verification
│   ├── auth_routes.py    # Auth endpoints (signup, login, verify, logout)
│   └── model_utils.py    # ML model loading & prediction logic
```

---

## Environment Setup

### Virtual Environment

The project uses a virtual environment named **`aqi`** located at `fastapi/aqi/`.

```bash
# Activate
source fastapi/aqi/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Environment Variables (`.env`)

| Variable         | Description                    | Default                |
| ---------------- | ------------------------------ | ---------------------- |
| `PG_USER`        | PostgreSQL username            | `aqi_user`             |
| `PG_PASSWORD`    | PostgreSQL password            | `password123`          |
| `PG_DB`          | PostgreSQL database name       | `aqi_db`               |
| `PG_HOST`        | PostgreSQL host                | `db`                   |
| `PG_PORT`        | PostgreSQL port                | `5432`                 |
| `MODEL_PATH`     | Path to the XGBoost model file | `/models/xgboost_aqi_model.pkl` |
| `LOCATIONS_PATH` | Path to location mapping JSON  | `/models/location_mapping.json` |
| `JWT_SECRET_KEY` | Secret key for signing JWTs    | `change-me-in-production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry (minutes) | `60` |
| `ENV_TYPE`       | `local` or `docker`            | `docker`               |

---

## Dependencies (`requirements.txt`)

```
fastapi
uvicorn[standard]
scikit-learn
joblib
pydantic
pandas
xgboost
bcrypt
python-jose[cryptography]
pydantic[email]
httpx
sqlalchemy
psycopg
psycopg-binary
python-dotenv
```

---

## Database Configuration (`db_config.py`)

Uses **SQLAlchemy 2.x** with the **psycopg (v3)** driver.

- Reads `PG_*` variables from `.env` (or `.env.local` when `ENV_TYPE=local`)
- Connection string format: `postgresql+psycopg://user:pass@host:port/db`
- Connection pool: `pool_size=5`, `max_overflow=10`, `pool_pre_ping=True`

### Exports

| Export          | Description                                              |
| --------------- | -------------------------------------------------------- |
| `DATABASE_URL`  | Full connection string                                   |
| `engine`        | SQLAlchemy engine instance                               |
| `SessionLocal`  | Session factory (`autocommit=False`, `autoflush=False`)  |
| `Base`          | Declarative base for ORM model definitions               |
| `get_db()`      | FastAPI dependency – yields a DB session per request     |
| `init_db()`     | Creates all tables from `Base.metadata` (idempotent)     |
| `check_connection()` | Returns `True` if the database is reachable         |

---

## Database Tables (`models.py`)

### `users` Table

| Column            | Type           | Constraints                  |
| ----------------- | -------------- | ---------------------------- |
| `id`              | `Integer`      | Primary key, auto-increment  |
| `username`        | `String(50)`   | Unique, not null, indexed    |
| `email`           | `String(100)`  | Unique, not null, indexed    |
| `hashed_password` | `String(255)`  | Not null (bcrypt hash)       |
| `full_name`       | `String(100)`  | Nullable                     |
| `is_active`       | `Boolean`      | Default `True`               |
| `created_at`      | `DateTime`     | Auto-set on creation         |
| `updated_at`      | `DateTime`     | Auto-set on creation/update  |

- Has a one-to-many relationship with `auth_tokens` (cascade delete)

### `auth_tokens` Table

| Column       | Type       | Constraints                              |
| ------------ | ---------- | ---------------------------------------- |
| `id`         | `Integer`  | Primary key                              |
| `user_id`    | `Integer`  | Foreign key → `users.id`, cascade delete |
| `token`      | `Text`     | Unique, not null, indexed                |
| `expires_at` | `DateTime` | Not null                                 |
| `created_at` | `DateTime` | Auto-set on creation                     |

- Tables are auto-created at app startup via `init_db()`

---

## Authentication System

### Password Hashing (`auth_utils.py`)

Uses **bcrypt** directly for password hashing.

| Function                              | Description                                 |
| ------------------------------------- | ------------------------------------------- |
| `hash_password(plain_password)`       | Returns bcrypt hash string                  |
| `verify_password(plain, hashed)`      | Returns `True` if password matches          |

### JWT Tokens (`auth_utils.py`)

Uses **python-jose** with HS256 algorithm.

| Function                                  | Description                                          |
| ----------------------------------------- | ---------------------------------------------------- |
| `create_access_token(data, expires_delta)` | Returns `(token_string, expiry_datetime)` tuple     |
| `decode_access_token(token)`              | Returns payload dict or `None` if invalid/expired    |
| `store_token(db, user_id, token, expires_at)` | Persists token in `auth_tokens` table           |
| `verify_token_in_db(db, token)`           | Returns `AuthToken` if valid, `None` if expired      |
| `revoke_token(db, token)`                 | Deletes token from DB (logout), returns `True`/`False` |

### Auth Dependency

`get_current_user` — extracts and validates the `Authorization: Bearer <token>` header. Use as a FastAPI dependency on any protected route:

```python
from app.auth_routes import get_current_user

@app.get("/protected")
def protected_route(current_user: User = Depends(get_current_user)):
    return {"message": f"Hello {current_user.username}"}
```

---

## API Endpoints

### Health & Prediction

| Method | Path         | Description                       | Auth Required |
| ------ | ------------ | --------------------------------- | ------------- |
| `GET`  | `/health`    | Health check                      | No            |
| `GET`  | `/locations` | List all available locations      | No            |
| `POST` | `/predict`   | Predict AQI from feature payload  | No            |

### Authentication (`/auth`)

| Method | Path            | Description                               | Auth Required |
| ------ | --------------- | ----------------------------------------- | ------------- |
| `POST` | `/auth/signup`  | Register a new user                       | No            |
| `POST` | `/auth/login`   | Login and get JWT token                   | No            |
| `GET`  | `/auth/verify`  | Verify token, return user details         | Yes           |
| `POST` | `/auth/logout`  | Revoke the current token                  | Yes           |

---

## API Usage Examples

### Signup

```bash
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "email": "admin@gmail.com",
    "password": "admin1234",
    "full_name": "Admin User",
    "is_admin": true
  }'
```

**Response (201):**
```json
{
  "id": 1,
  "username": "john",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2026-02-28T15:30:00"
}
```

### Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "password": "secret123"
  }'
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_at": "2026-02-28T16:30:00+00:00",
  "user": {
    "id": 1,
    "username": "john",
    "email": "john@example.com",
    "full_name": "John Doe",
    "is_active": true,
    "created_at": "2026-02-28T15:30:00"
  }
}
```

### Verify Token

```bash
curl -X GET http://localhost:8000/auth/verify \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..."
```

**Response (200):** Returns the `UserResponse` object.

### Logout

```bash
curl -X POST http://localhost:8000/auth/logout \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..."
```

**Response (200):**
```json
{
  "detail": "Successfully logged out"
}
```

---

## Auth Flow Summary

```
1. User signs up   →  POST /auth/signup   →  password is bcrypt-hashed → stored in `users` table
2. User logs in    →  POST /auth/login    →  credentials verified → JWT created → stored in `auth_tokens` table → token returned
3. Protected call  →  Authorization: Bearer <token>  →  token verified in DB + JWT decoded → user returned
4. User logs out   →  POST /auth/logout   →  token deleted from `auth_tokens` table
```

---

## Running the App

```bash
# Activate venv
source fastapi/aqi/bin/activate

# Start server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The app will:
1. Load the ML model and location mappings
2. Connect to PostgreSQL and auto-create `users` and `auth_tokens` tables
3. Serve on `http://localhost:8000`
4. Swagger docs available at `http://localhost:8000/docs`


python3 -m pip -m install --force-reinstall -r requirement.txt