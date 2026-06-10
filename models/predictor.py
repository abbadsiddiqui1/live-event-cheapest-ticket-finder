from datetime import date, timedelta
from typing import List, Tuple

from data_sources.base import interpolate_curve
from models.schemas import OptimalWindow, PricePoint, Prediction

# Per-category price-decay curves: {days_before_event: price_multiplier}
# Multipliers are relative to the 60-day baseline price.
# Shape encodes real-world secondary-market behaviour for each category.
CATEGORY_CURVES = {
    "nba": {1: 1.55, 3: 1.20, 7: 0.92, 14: 0.76, 21: 0.72, 30: 0.80, 45: 0.90, 60: 1.00},
    "nfl": {1: 1.75, 3: 1.40, 7: 1.05, 14: 0.87, 21: 0.82, 30: 0.88, 45: 0.95, 60: 1.00},
    "f1":  {1: 1.80, 3: 1.45, 7: 1.12, 14: 1.00, 21: 1.00, 30: 1.05, 45: 1.18, 60: 1.30},
    "concerts": {1: 1.60, 3: 1.30, 7: 1.05, 14: 0.88, 21: 0.82, 30: 0.88, 45: 0.98, 60: 1.08},
    "world_cup":{1: 2.20, 3: 1.60, 7: 1.25, 14: 1.15, 21: 1.20, 30: 1.28, 45: 1.42, 60: 1.55},
}

# Per-category metadata
CATEGORY_PROFILES = {
    "nba": {
        "base_confidence": 0.82,
        "description": "NBA secondary-market prices bottom out 2–3 weeks before tip-off then spike sharply on game day.",
    },
    "nfl": {
        "base_confidence": 0.78,
        "description": "NFL prices dip 2–3 weeks out then surge in the final week as local demand peaks.",
    },
    "f1": {
        "base_confidence": 0.85,
        "description": "F1 tickets start expensive and stay relatively stable — the best value appears 2–3 weeks before race day.",
    },
    "concerts": {
        "base_confidence": 0.72,
        "description": "Concert prices dip 2–3 weeks before the show as initial hype fades, then climb again as the date nears.",
    },
    "world_cup": {
        "base_confidence": 0.88,
        "description": "World Cup tickets are always in high demand; prices are lowest 2–3 weeks before the match and spike heavily in the final days.",
    },
}


def _find_optimal_window(curve: dict, days_until_event: int) -> Tuple[int, int, float]:
    """
    Scan the curve across all remaining days and find where prices are lowest.
    Returns (window_start_days_before, window_end_days_before, min_multiplier).
    The window contains all days within 5 % of the minimum multiplier.
    """
    if days_until_event <= 0:
        return 1, 1, interpolate_curve(curve, 1)

    min_mult = min(interpolate_curve(curve, d) for d in range(1, days_until_event + 1))
    threshold = min_mult * 1.05
    window = [d for d in range(1, days_until_event + 1)
              if interpolate_curve(curve, d) <= threshold]

    if not window:
        return 1, 1, min_mult
    return max(window), min(window), min_mult  # start = further from event, end = closer


def _price_trend(history: list) -> str:
    """Simple trend from last 7 data points."""
    if len(history) < 7:
        return "stable"
    recent = [p.price for p in history[-7:]]
    slope = (recent[-1] - recent[0]) / len(recent)
    if slope > 1.5:
        return "rising"
    if slope < -1.5:
        return "declining"
    return "stable"


def _confidence(
    base_conf: float,
    days_until_event: int,
    window_start: int,
    window_end: int,
    history_len: int,
) -> float:
    # Data quality
    data_factor = min(1.0, history_len / 45)

    # Temporal factor: highest confidence when near the optimal window
    mid_window = (window_start + window_end) / 2
    distance = abs(days_until_event - mid_window)
    temporal_factor = max(0.65, 1.0 - distance / 60)

    return round(min(0.97, base_conf * data_factor * temporal_factor), 2)


def predict(
    category: str,
    event_id: str,
    event_date: date,
    price_history: List[PricePoint],
) -> Prediction:
    curve   = CATEGORY_CURVES[category]
    profile = CATEGORY_PROFILES[category]

    today             = date.today()
    days_until_event  = (event_date - today).days
    current_price     = price_history[-1].price

    # Infer base price from current price and its position on the curve
    current_mult = interpolate_curve(curve, max(1, days_until_event))
    base_price   = current_price / current_mult if current_mult else current_price

    # Find optimal window and predicted minimum
    win_start, win_end, min_mult = _find_optimal_window(curve, max(1, days_until_event))
    predicted_min = round(base_price * min_mult, 2)
    savings_pct   = round((current_price - predicted_min) / current_price * 100, 1)

    win_start_date = (event_date - timedelta(days=win_start)).isoformat()
    win_end_date   = (event_date - timedelta(days=win_end)).isoformat()

    # Recommendation
    if days_until_event <= 3:
        rec = "LAST CHANCE"
    elif days_until_event < win_end:
        rec = "LAST CHANCE"
    elif win_end <= days_until_event <= win_start:
        rec = "BUY NOW"
    elif days_until_event <= win_start + 7:
        rec = "BUY SOON"
    else:
        rec = "WAIT"

    # Reasoning
    trend = _price_trend(price_history)
    trend_str = {"rising": "rising", "declining": "falling", "stable": "holding steady"}[trend]
    if rec == "BUY NOW":
        action = f"You are currently in the optimal buy window ({win_end}–{win_start} days before the event). Prices are {trend_str}."
    elif rec == "BUY SOON":
        days_to_window = days_until_event - win_start
        action = f"The optimal window opens in ~{days_to_window} day(s). Prices are {trend_str} — consider buying shortly."
    elif rec == "WAIT":
        action = f"Prices are expected to decline further. The optimal window starts ~{win_start} days before the event ({win_start_date})."
    else:
        action = f"The optimal buy window has passed. Prices typically rise sharply in the final days — act quickly."

    reasoning = f"{profile['description']} {action} Predicted minimum: ${predicted_min:,.2f} (save ~{savings_pct}%)."

    # Projected future prices
    projected: List[PricePoint] = []
    for d in range(max(1, days_until_event), 0, -1):
        proj_date = (event_date - timedelta(days=d)).isoformat()
        proj_mult = interpolate_curve(curve, d)
        projected.append(PricePoint(date=proj_date, price=round(base_price * proj_mult, 2)))

    conf = _confidence(
        profile["base_confidence"], days_until_event, win_start, win_end, len(price_history)
    )

    return Prediction(
        event_id=event_id,
        category=category,
        current_price=current_price,
        predicted_min_price=predicted_min,
        savings_pct=max(0.0, savings_pct),
        optimal_window=OptimalWindow(
            start_days_before=win_start,
            end_days_before=win_end,
            start_date=win_start_date,
            end_date=win_end_date,
        ),
        recommendation=rec,
        confidence=conf,
        reasoning=reasoning,
        days_until_event=days_until_event,
        price_trend=trend,
        projected_prices=projected,
    )
