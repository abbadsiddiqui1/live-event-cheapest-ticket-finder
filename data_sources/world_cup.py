from datetime import date, timedelta
from typing import List

from data_sources.base import BaseDataSource, generate_mock_history
from models.schemas import Event, PricePoint

TODAY = date.today()

# World Cup: always expensive; slight dip 2 weeks out, enormous spike in final days
CURVE = {1: 2.20, 3: 1.60, 7: 1.25, 14: 1.15, 21: 1.20, 30: 1.28, 45: 1.42, 60: 1.55}

_EVENTS = [
    {"id": "wc_001", "name": "2026 FIFA World Cup – USA vs England (Group Stage)",
     "venue": "SoFi Stadium, Inglewood, CA", "base_price": 650.0,
     "offset_days": 4, "seed": 5001},
    {"id": "wc_002", "name": "2026 FIFA World Cup – Brazil vs Argentina (Group Stage)",
     "venue": "MetLife Stadium, East Rutherford, NJ", "base_price": 720.0,
     "offset_days": 16, "seed": 5002},
    {"id": "wc_003", "name": "2026 FIFA World Cup – Final",
     "venue": "MetLife Stadium, East Rutherford, NJ", "base_price": 1800.0,
     "offset_days": 39, "seed": 5003},
]


class WorldCupDataSource(BaseDataSource):
    category = "world_cup"

    def get_events(self) -> List[Event]:
        events = []
        for e in _EVENTS:
            event_date = TODAY + timedelta(days=e["offset_days"])
            history = self.get_price_history(e["id"])
            events.append(Event(
                id=e["id"],
                name=e["name"],
                category="world_cup",
                venue=e["venue"],
                event_date=event_date,
                days_until_event=e["offset_days"],
                current_price=history[-1].price,
            ))
        return events

    def get_price_history(self, event_id: str) -> List[PricePoint]:
        cfg = next((e for e in _EVENTS if e["id"] == event_id), None)
        if not cfg:
            raise ValueError(f"World Cup event not found: {event_id}")
        event_date = TODAY + timedelta(days=cfg["offset_days"])
        return generate_mock_history(
            event_date=event_date,
            base_price=cfg["base_price"],
            curve=CURVE,
            seed=cfg["seed"],
        )

    # ── Real API integration point ────────────────────────────────────────────
    # def _fetch_from_fifa_marketplace(self, event_id: str):
    #     raise NotImplementedError
