from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import joblib
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field


# Keep the feature order explicit so training and inference stay aligned.
FEATURE_ORDER = [
    "MedInc",
    "HouseAge",
    "AveRooms",
    "AveBedrms",
    "Population",
    "AveOccup",
    "Latitude",
    "Longitude",
]


# Resolve paths relative to this file so the app works both locally and in Docker.
APP_DIR = Path(__file__).resolve().parent
MODEL_PATH = APP_DIR / "model.pkl"
TEMPLATES_DIR = APP_DIR / "templates"
STATIC_DIR = APP_DIR / "static"


class PredictionInput(BaseModel):
    # Median income of the block group.
    MedInc: float = Field(..., ge=0, description="Median income")
    # Median age of houses in the block group.
    HouseAge: float = Field(..., ge=0, description="House age")
    # Average number of rooms.
    AveRooms: float = Field(..., ge=0, description="Average rooms")
    # Average number of bedrooms.
    AveBedrms: float = Field(..., ge=0, description="Average bedrooms")
    # Population in the block group.
    Population: float = Field(..., ge=0, description="Population")
    # Average household occupancy.
    AveOccup: float = Field(..., ge=0, description="Average occupancy")
    # Latitude of the block group.
    Latitude: float = Field(..., ge=-90, le=90, description="Latitude")
    # Longitude of the block group.
    Longitude: float = Field(..., ge=-180, le=180, description="Longitude")


class PredictionResponse(BaseModel):
    # Return a simple dollar amount to keep the API beginner-friendly.
    prediction: int


def load_model() -> Any:
    # Fail fast if the model artifact is missing so deployment problems are obvious.
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
    return joblib.load(MODEL_PATH)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the model once at startup instead of on every request.
    app.state.model = load_model()
    yield


app = FastAPI(title="House Price Prediction API", lifespan=lifespan)

# Mount static files even though the app currently uses only plain HTML.
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/", response_model=dict)
def root() -> dict:
    # Keep the root path as a small health-style message, as requested.
    return {"message": "House Price Prediction API Running"}


@app.get("/ui", response_class=HTMLResponse)
def ui(request: Request) -> HTMLResponse:
    # Serve the minimal browser form from FastAPI itself.
    return templates.TemplateResponse(request=request, name="index.html")


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: PredictionInput) -> PredictionResponse:
    # Convert the validated input into the exact feature order used during training.
    values = [[getattr(payload, feature) for feature in FEATURE_ORDER]]
    model = app.state.model

    # California housing targets are measured in 100k units, so scale to dollars.
    raw_prediction = float(model.predict(values)[0]) * 100000
    prediction = int(round(raw_prediction))

    return PredictionResponse(prediction=prediction)
