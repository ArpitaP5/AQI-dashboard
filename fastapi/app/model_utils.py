import joblib
import os
from pathlib import Path
from typing import Mapping, Union
import json
import pandas as pd
from dotenv import load_dotenv

# Load .env.local for local, .env for docker
env_type = os.environ.get("ENV_TYPE", "docker")
if env_type == "local":
    load_dotenv(".env.local")
else:
    load_dotenv(".env")

from app.schemas import PREDICTOR_COLUMNS, Features

_model = None
_locations = None
_location_map = None
_locations = None
_location_map = None

MODEL_PATH = Path(r"app/models/xgboost_aqi_model.pkl")
LOCATION_PATH = Path(r"app/models/location_mapping.json")

def load_model():
    global _model
    print(f"Trying to load model from: {MODEL_PATH}")
    if not MODEL_PATH.exists():
        print(f"Model file not found at {MODEL_PATH}. Listing /app/models contents:")
        try:
            print(os.listdir("/app/models"))
        except Exception as e:
            print(f"Error listing /app/models: {e}")
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    return _model

def load_location_list() -> dict:
    global _locations
    if _locations is None:
        # let's load the json file of having all the locations with there codes in models directory with location_mapping.json
        with open(LOCATION_PATH, 'r') as f:
            _locations = json.load(f)
    return _locations

def get_location_list() -> dict:
    """Return the loaded location list."""
    global _locations
    if _locations is None:
        return load_location_list()
    return _locations

def _normalize_payload(features_input: Union[Features, Mapping[str, float]]) -> Mapping[str, float]:
    """Return a dict ordered to match the training column layout."""
    if isinstance(features_input, Features):
        return features_input.to_row()

    if isinstance(features_input, Mapping):
        missing = [column for column in PREDICTOR_COLUMNS if column not in features_input]
        if missing:
            raise ValueError(f"Missing required features: {missing}")
        return {column: features_input[column] for column in PREDICTOR_COLUMNS}

    raise TypeError("Unsupported feature payload type for prediction.")


def predict(features_input: Union[Features, Mapping[str, float]]) -> list:
    """Generate AQI predictions for a single observation."""
    model = load_model()
    row = _normalize_payload(features_input)
    frame = pd.DataFrame([row], columns=PREDICTOR_COLUMNS)
    predictions = model.predict(frame)
    return predictions.tolist()