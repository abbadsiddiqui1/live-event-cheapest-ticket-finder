from datetime import date, timedelta
from typing import List

from data_sources.base import BaseDataSource, generate_mock_history
from models.schemas import Event, PricePoint

TODAY = date.today()

# F1: tickets start expensive, best value at 2–3 weeks out, spike race week
CURVE = {1: 1.80, 3: 1.45, 7: 1.12, 14: 1.00, 21: 1.00, 30: 1.05, 45: 1.18, 60: 1.30}

_EVENTS = [
    {"id": "f1_001", "name": "British Grand Prix – Silverstone",
     "venue": "Silverstone Circuit, Northamptonshire, UK", "base_price": 380.0,
     "offset_days": 25, "seed": 3001},
    {"id": "f1_002", "name": "Hungarian Grand Prix – Hungaroring",
     "venue": "Hungaroring, Mogyoród, Hungary", "base_price": 320.0,
     "offset_days": 46, "seed": 3002},
    {"id": "f1_003", "name": "Italian Grand Prix – Monza",
     "venue": "Autodromo Nazionale Monza, Italy", "base_price": 340.0,
     "offset_days": 88, "seed": 3003},
]


class F1DataSource(BaseDataSource):
    category = "f1"

    def get_events(self) -> List[Event]:
        events = []
        for e in _EVENTS:
            event_date = TODAY + timedelta(days=e["offset_days"])
            history = self.get_price_history(e["id"])
            events.append(Event(
                id=e["id"],
                name=e["name"],
                category="f1",
                venue=e["venue"],
                event_date=event_date,
                days_until_event=e["offset_days"],
                current_price=history[-1].price,
            ))
        return events

    def get_price_history(self, event_id: str) -> List[PricePoint]:
        cfg = next((e for e in _EVENTS if e["id"] == event_id), None)
        if not cfg:
            raise ValueError(f"F1 event not found: {event_id}")
        event_date = TODAY + timedelta(days=cfg["offset_days"])
        return generate_mock_history(
            event_date=event_date,
            base_price=cfg["base_price"],
            curve=CURVE,
            seed=cfg["seed"],
        )

    # ── Real API integration point ────────────────────────────────────────────
    # def _fetch_from_f1_official(self, event_id: str):
    #     raise NotImplementedError
