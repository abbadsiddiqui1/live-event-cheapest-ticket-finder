from pydantic import BaseModel
from datetime import date
from typing import List, Optional


class Event(BaseModel):
    id: str
    name: str
    category: str
    venue: str
    event_date: date
    days_until_event: int
    current_price: float


class PricePoint(BaseModel):
    date: str
    price: float


class OptimalWindow(BaseModel):
    start_days_before: int   # higher = earlier on calendar
    end_days_before: int     # lower = closer to event
    start_date: str
    end_date: str


class Prediction(BaseModel):
    event_id: str
    category: str
    current_price: float
    predicted_min_price: float
    savings_pct: float
    optimal_window: OptimalWindow
    recommendation: str       # BUY NOW | BUY SOON | WAIT | LAST CHANCE
    confidence: float         # 0.0–1.0
    reasoning: str
    days_until_event: int
    price_trend: str          # rising | declining | stable
    projected_prices: List[PricePoint]
