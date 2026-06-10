from datetime import date, timedelta
from typing import List

from data_sources.base import BaseDataSource, generate_mock_history
from models.schemas import Event, PricePoint

TODAY = date.today()

# NFL: prices dip 2–3 weeks out, surge in the final week
CURVE = {1: 1.75, 3: 1.40, 7: 1.05, 14: 0.87, 21: 0.82, 30: 0.88, 45: 0.95, 60: 1.00}

_EVENTS = [
    {"id": "nfl_001", "name": "Chiefs vs Bills – Week 1",
     "venue": "Arrowhead Stadium, Kansas City, MO", "base_price": 290.0,
     "offset_days": 92, "seed": 2001},
    {"id": "nfl_002", "name": "Cowboys vs Giants – Week 2",
     "venue": "AT&T Stadium, Arlington, TX", "base_price": 265.0,
     "offset_days": 95, "seed": 2002},
    {"id": "nfl_003", "name": "Bears vs Packers – Week 5",
     "venue": "Lambeau Field, Green Bay, WI", "base_price": 240.0,
     "offset_days": 116, "seed": 2003},
]


class NFLDataSource(BaseDataSource):
    category = "nfl"

    def get_events(self) -> List[Event]:
        events = []
        for e in _EVENTS:
            event_date = TODAY + timedelta(days=e["offset_days"])
            history = self.get_price_history(e["id"])
            events.append(Event(
                id=e["id"],
                name=e["name"],
                category="nfl",
                venue=e["venue"],
                event_date=event_date,
                days_until_event=e["offset_days"],
                current_price=history[-1].price,
            ))
        return events

    def get_price_history(self, event_id: str) -> List[PricePoint]:
        cfg = next((e for e in _EVENTS if e["id"] == event_id), None)
        if not cfg:
            raise ValueError(f"NFL event not found: {event_id}")
        event_date = TODAY + timedelta(days=cfg["offset_days"])
        return generate_mock_history(
            event_date=event_date,
            base_price=cfg["base_price"],
            curve=CURVE,
            seed=cfg["seed"],
        )

    # ── Real API integration point ────────────────────────────────────────────
    # def _fetch_from_ticketmaster(self, event_id: str):
    #     raise NotImplementedError
