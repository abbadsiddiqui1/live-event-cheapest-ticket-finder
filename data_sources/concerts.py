from datetime import date, timedelta
from typing import List

from data_sources.base import BaseDataSource, generate_mock_history
from models.schemas import Event, PricePoint

TODAY = date.today()

# Concerts: initial hype fades, best window 2–3 weeks out, late surge as show nears
CURVE = {1: 1.60, 3: 1.30, 7: 1.05, 14: 0.88, 21: 0.82, 30: 0.88, 45: 0.98, 60: 1.08}

_EVENTS = [
    {"id": "concert_001", "name": "Kendrick Lamar – Grand National Tour",
     "venue": "SoFi Stadium, Inglewood, CA", "base_price": 195.0,
     "offset_days": 24, "seed": 4001},
    {"id": "concert_002", "name": "Taylor Swift – Eras Tour (Finale)",
     "venue": "MetLife Stadium, East Rutherford, NJ", "base_price": 280.0,
     "offset_days": 66, "seed": 4002},
    {"id": "concert_003", "name": "Billie Eilish – Hit Me Hard and Soft Tour",
     "venue": "Madison Square Garden, New York, NY", "base_price": 175.0,
     "offset_days": 102, "seed": 4003},
]


class ConcertsDataSource(BaseDataSource):
    category = "concerts"

    def get_events(self) -> List[Event]:
        events = []
        for e in _EVENTS:
            event_date = TODAY + timedelta(days=e["offset_days"])
            history = self.get_price_history(e["id"])
            events.append(Event(
                id=e["id"],
                name=e["name"],
                category="concerts",
                venue=e["venue"],
                event_date=event_date,
                days_until_event=e["offset_days"],
                current_price=history[-1].price,
            ))
        return events

    def get_price_history(self, event_id: str) -> List[PricePoint]:
        cfg = next((e for e in _EVENTS if e["id"] == event_id), None)
        if not cfg:
            raise ValueError(f"Concert event not found: {event_id}")
        event_date = TODAY + timedelta(days=cfg["offset_days"])
        return generate_mock_history(
            event_date=event_date,
            base_price=cfg["base_price"],
            curve=CURVE,
            seed=cfg["seed"],
        )

    # ── Real API integration point ────────────────────────────────────────────
    # def _fetch_from_stubhub(self, event_id: str):
    #     raise NotImplementedError
