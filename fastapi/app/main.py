from fastapi import FastAPI, HTTPException, Request, Body, Depends
from sqlalchemy.orm import Session

from app.schemas import Features
from app.model_utils import predict, load_model
from fastapi.middleware.cors import CORSMiddleware
from app.db_config import init_db, SessionLocal, get_db
from app.auth_routes import router as auth_router
from app.city_routes import router as city_router
from app.models import CityDefault

app = FastAPI(title="SKLearn Model API", version="1.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],  # Or specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def seed_city_defaults():
    """Seed city_defaults table from the bundled JSON if the table is empty."""
    import json
    from pathlib import Path

    db = SessionLocal()
    try:
        count = db.query(CityDefault).count()
        if count > 0:
            print(f"city_defaults already has {count} rows – skipping seed.")
            return

        seed_file = Path(__file__).parent.parent / "seed" / "aqi-defaults.json"
        if not seed_file.exists():
            print(f"Seed file not found at {seed_file} – skipping seed.")
            return

        # Load location mapping
        # Use .parent to get the directory first
        mapping_file = Path(__file__).parent / "app" / "models" / "location_mapping.json"

        #mapping_file = Path(__file__) / "models" / "location_mapping.json"
        with open(mapping_file) as f:
            mapping = json.load(f)
        city_to_code = mapping["city_to_code"]

        # Assign codes for missing cities
        next_code = max(city_to_code.values()) + 1
        for city in ["Chennai", "Kolkata"]:
            if city not in city_to_code:
                city_to_code[city] = next_code
                next_code += 1

        with open(seed_file) as f:
            data = json.load(f)

        for city_name, defaults in data.items():
            city_code = city_to_code.get(city_name)
            if city_code is None:
                print(f"Warning: No city_code for {city_name}, skipping.")
                continue
            city = CityDefault(city_name=city_name, city_code=city_code, **defaults)
            db.add(city)

        db.commit()
        print(f"Seeded {len(data)} cities into city_defaults.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding city_defaults: {e}")
    finally:
        db.close()


@app.on_event("startup")
def startup_event():
    load_model() 
    init_db()  # create users, auth_tokens & city_defaults tables if they don't exist
    seed_city_defaults()  # populate city_defaults from JSON seed if empty



@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/locations")
def get_locations(db: Session = Depends(get_db)):
    """Return mapping of city name -> city_code from city_defaults table."""
    cities = db.query(CityDefault.city_name, CityDefault.city_code).all()
    return [
        {"name": name, "code": code}
        for name, code in cities
    ]

# @app.post("/predict")
# async def predict_endpoint(payload: dict = Body(...)):
#     print("Raw payload received:", payload)
#     # Optionally, try to construct Features(**payload) here to see the error
#     return {"received": payload}

@app.post("/predict")
async def predict_endpoint(payload: Features, request: Request):
    # log the raw request body for debugging
    body = await request.body()
    print(f"Raw request body: {body.decode()}")
    print(f"Received payload for prediction: {payload}")
    try:
        preds = predict(payload)
        return {"predictions": preds}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
    

# ── Auth routes ──────────────────────────────────────────────────────
app.include_router(auth_router)

# ── City defaults routes ─────────────────────────────────────────────
app.include_router(city_router)