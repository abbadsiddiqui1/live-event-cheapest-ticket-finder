# Live Event Cheapest Ticket Finder

A price-forecasting web app that predicts the cheapest time to buy tickets for live events across NBA, NFL, F1, concerts, and the World Cup.

## Concept

Each event category follows a distinct price-decay curve on the secondary market. NBA playoff tickets bottom out 2–3 weeks before tip-off then spike on game day. F1 tickets start expensive and dip slightly 2–3 weeks before race day. World Cup tickets are always in high demand but are relatively cheapest 2 weeks out.

This app models those patterns per category, ingests historical pricing data (mock by default, with clear integration points for real APIs), and tells you the optimal window to buy — along with the predicted lowest price and a confidence indicator.

## Project Structure

```
live-event-cheapest-ticket-finder/
├── main.py                    # FastAPI app — routes + static file serving
├── requirements.txt
├── data_sources/
│   ├── __init__.py            # Category registry (add new sources here)
│   ├── base.py                # Abstract base class + mock data generator
│   ├── nba.py
│   ├── nfl.py
│   ├── f1.py
│   ├── concerts.py
│   └── world_cup.py
├── models/
│   ├── schemas.py             # Pydantic models
│   └── predictor.py          # Per-category price-decay curves + prediction logic
└── static/
    └── index.html             # Single-page dashboard (Chart.js)
```

## Setup

**Requirements:** Python 3.9+

```bash
pip install -r requirements.txt
```

## Running

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000` to view the dashboard.

Interactive API docs: `http://localhost:8000/docs`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/categories` | List all event categories |
| GET | `/api/events/{category}` | List events for a category |
| GET | `/api/events/{category}/{event_id}/history` | 60-day price history |
| GET | `/api/events/{category}/{event_id}/prediction` | Buy recommendation + forecast |

### Example Responses

**GET /api/categories**
```json
[
  {"id": "nba", "label": "NBA"},
  {"id": "nfl", "label": "NFL"},
  {"id": "f1",  "label": "F1"},
  {"id": "concerts",  "label": "Concerts"},
  {"id": "world_cup", "label": "World Cup"}
]
```

**GET /api/events/nba/nba_003/prediction**
```json
{
  "event_id": "nba_003",
  "category": "nba",
  "current_price": 381.60,
  "predicted_min_price": 345.60,
  "savings_pct": 9.4,
  "optimal_window": {
    "start_days_before": 21,
    "end_days_before": 14,
    "start_date": "2026-06-10",
    "end_date": "2026-06-17"
  },
  "recommendation": "BUY NOW",
  "confidence": 0.79,
  "reasoning": "NBA secondary-market prices bottom out 2–3 weeks before tip-off...",
  "days_until_event": 15,
  "price_trend": "declining",
  "projected_prices": [...]
}
```

## Prediction Logic

The predictor uses per-category **price-decay curves** — piecewise linear functions mapping days-before-event to a price multiplier. It:

1. Infers a base price from the current price and its position on the curve.
2. Scans the curve across all remaining days to find the minimum price window.
3. Compares the current position to that window to generate a recommendation.
4. Adjusts confidence based on category reliability, historical data volume, and proximity to the optimal window.

Recommendations: `BUY NOW` · `BUY SOON` · `WAIT` · `LAST CHANCE`

## Adding a Real Data Source

Each category module follows the same interface. To plug in a live ticketing API (StubHub, SeatGeek, Ticketmaster, etc.):

1. Override `get_events()` and `get_price_history()` in the category's data source class.
2. Replace the `generate_mock_history()` call with a real API request.
3. The commented `_fetch_from_api()` stubs in each module mark the integration points.
4. No other files need to change.

## Adding a New Category

1. Create `data_sources/yourcategory.py` following the pattern of an existing module.
2. Register it in `data_sources/__init__.py`:
   ```python
   from data_sources.yourcategory import YourDataSource
   REGISTRY["yourcategory"] = YourDataSource()
   CATEGORY_LABELS["yourcategory"] = "Your Category"
   ```
3. Add a curve entry to `CATEGORY_CURVES` in `models/predictor.py`.
