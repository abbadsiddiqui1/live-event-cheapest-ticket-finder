from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from typing import List

from data_sources import REGISTRY, CATEGORY_LABELS
from models.predictor import predict
from models.schemas import Event, PricePoint, Prediction

app = FastAPI(title="Live Event Cheapest Ticket Finder", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse("static/index.html")


@app.get("/api/categories")
async def get_categories():
    return [{"id": k, "label": v} for k, v in CATEGORY_LABELS.items()]


@app.get("/api/events/{category}", response_model=List[Event])
async def get_events(category: str):
    if category not in REGISTRY:
        raise HTTPException(status_code=404, detail=f"Category '{category}' not found")
    return REGISTRY[category].get_events()


@app.get("/api/events/{category}/{event_id}/history", response_model=List[PricePoint])
async def get_price_history(category: str, event_id: str):
    if category not in REGISTRY:
        raise HTTPException(status_code=404, detail=f"Category '{category}' not found")
    try:
        return REGISTRY[category].get_price_history(event_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/events/{category}/{event_id}/prediction", response_model=Prediction)
async def get_prediction(category: str, event_id: str):
    if category not in REGISTRY:
        raise HTTPException(status_code=404, detail=f"Category '{category}' not found")
    source = REGISTRY[category]
    try:
        history = source.get_price_history(event_id)
        event   = next(e for e in source.get_events() if e.id == event_id)
    except (ValueError, StopIteration) as e:
        raise HTTPException(status_code=404, detail=str(e))

    return predict(
        category=category,
        event_id=event_id,
        event_date=event.event_date,
        price_history=history,
    )
