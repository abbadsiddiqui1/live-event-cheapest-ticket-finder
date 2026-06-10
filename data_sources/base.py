from abc import ABC, abstractmethod
from datetime import date, timedelta
from typing import List
import random

from models.schemas import Event, PricePoint


def interpolate_curve(curve: dict, days_before: int) -> float:
    """
    Linearly interpolate a price multiplier from a curve dict.
    curve: {days_before_event (int): price_multiplier (float)}
    """
    points = sorted(curve.items())  # ascending by days_before
    days_list = [p[0] for p in points]
    mult_list  = [p[1] for p in points]

    if days_before <= days_list[0]:
        return mult_list[0]
    if days_before >= days_list[-1]:
        return mult_list[-1]

    for i in range(len(days_list) - 1):
        d1, d2 = days_list[i], days_list[i + 1]
        if d1 <= days_before <= d2:
            t = (days_before - d1) / (d2 - d1)
            return mult_list[i] + t * (mult_list[i + 1] - mult_list[i])

    return mult_list[-1]


def generate_mock_history(
    event_date: date,
    base_price: float,
    curve: dict,
    seed: int = 42,
    noise_pct: float = 0.04,
    days_of_history: int = 60,
) -> List[PricePoint]:
    """
    Generate synthetic daily price history leading up to today.

    Integration point: replace this with a real API call to a ticketing
    platform (StubHub, SeatGeek, Ticketmaster, etc.) to fetch live data.
    """
    rng = random.Random(seed)
    today = date.today()
    history: List[PricePoint] = []

    for i in range(days_of_history):
        d = today - timedelta(days=days_of_history - 1 - i)
        days_before = (event_date - d).days
        if days_before < 0:
            continue
        multiplier = interpolate_curve(curve, days_before)
        noise = 1 + rng.uniform(-noise_pct, noise_pct)
        price = round(base_price * multiplier * noise, 2)
        history.append(PricePoint(date=d.isoformat(), price=price))

    return history


class BaseDataSource(ABC):
    """
    Shared interface all event-category data sources must implement.

    To plug in a real data source:
    1. Subclass this and override get_events() and get_price_history().
    2. Call your live API inside those methods instead of returning mock data.
    3. Register the new class in data_sources/__init__.py.
    """

    category: str

    @abstractmethod
    def get_events(self) -> List[Event]:
        """Return available events for this category."""

    @abstractmethod
    def get_price_history(self, event_id: str) -> List[PricePoint]:
        """Return daily price history for a specific event."""

    def get_current_price(self, event_id: str) -> float:
        history = self.get_price_history(event_id)
        if not history:
            raise ValueError(f"No price data for event {event_id}")
        return history[-1].price
