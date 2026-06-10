from datetime import date, timedelta
from typing import List

from data_sources.base import BaseDataSource, generate_mock_history
from models.schemas import Event, PricePoint

TODAY = date.today()

# Secondary-market NBA curve: prices dip 3 weeks out, spike on game day
CURVE = {1: 1.55, 3: 1.20, 7: 0.92, 14: 0.76, 21: 0.72, 30: 0.80, 45: 0.90, 60: 1.00}

_EVENTS = [
    {"id": "nba_001", "name": "Celtics vs Heat – Playoff Round 2, Game 1",
     "venue": "TD Garden, Boston, MA", "base_price": 210.0,
     "offset_days": 2, "seed": 1001},
    {"id": "nba_002", "name": "Lakers vs Warriors – Playoff Round 2, Game 3",
     "venue": "Crypto.com Arena, Los Angeles, CA", "base_price": 195.0,
     "offset_days": 8, "seed": 1002},
    {"id": "nba_003", "name": "NBA Finals – Game 1",
     "venue": "Chase Center, San Francisco, CA", "base_price": 480.0,
     "offset_days": 15, "seed": 1003},
]


class NBADataSource(BaseDataSource):
    category = "nba"

    def get_events(self) -> List[Event]:
        events = []
        for e in _EVENTS:
            event_date = TODAY + timedelta(days=e["offset_days"])
            history = self.get_price_history(e["id"])
            events.append(Event(
                id=e["id"],
                name=e["name"],
                category="nba",
                venue=e["venue"],
                event_date=event_date,
                days_until_event=e["offset_days"],
                current_price=history[-1].price,
            ))
        return events

    def get_price_history(self, event_id: str) -> List[PricePoint]:
        cfg = next((e for e in _EVENTS if e["id"] == event_id), None)
        if not cfg:
            raise ValueError(f"NBA event not found: {event_id}")
        event_date = TODAY + timedelta(days=cfg["offset_days"])
        return generate_mock_history(
            event_date=event_date,
            base_price=cfg["base_price"],
            curve=CURVE,
            seed=cfg["seed"],
        )

    # ── Real API integration point ────────────────────────────────────────────
    # def _fetch_from_seatgeek(self, event_id: str):
    #     """Replace mock data with live SeatGeek / StubHub prices."""
    #     raise NotImplementedError
