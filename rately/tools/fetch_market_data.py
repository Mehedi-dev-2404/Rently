import os
import json
from pathlib import Path


MOCK_DATA = {
    "Shoreditch": {
        "occupancy_rate": 0.82,
        "avg_daily_rate": 145.0,
        "demand_level": "high",
        "seasonality_note": "Peak summer demand, elevated rates expected",
        "using_cached_data": False,
    },
    "default": {
        "occupancy_rate": 0.70,
        "avg_daily_rate": 110.0,
        "demand_level": "medium",
        "seasonality_note": "Typical demand for the period",
        "using_cached_data": False,
    },
}


def fetch_market_data(neighbourhood: str, city: str = "London") -> dict:
    if os.environ.get("MOCK_MODE", "").lower() == "true":
        data = MOCK_DATA.get(neighbourhood, MOCK_DATA["default"]).copy()
        return data

    import requests
    from config import settings

    cache_path = Path(f".tmp/market_{neighbourhood.lower()}.json")

    try:
        response = requests.get(
            "https://api.airroi.io/v1/market",
            headers={"Authorization": f"Bearer {settings.AIRROI_API_KEY}"},
            params={"neighbourhood": neighbourhood, "city": city},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        result = {
            "occupancy_rate": data.get("occupancy_rate", 0.70),
            "avg_daily_rate": data.get("avg_daily_rate", 110.0),
            "demand_level": data.get("demand_level", "medium"),
            "seasonality_note": data.get("seasonality_note", ""),
            "using_cached_data": False,
        }
        cache_path.parent.mkdir(exist_ok=True)
        cache_path.write_text(json.dumps(result))
        return result

    except Exception:
        if cache_path.exists():
            cached = json.loads(cache_path.read_text())
            cached["using_cached_data"] = True
            return cached
        raise RuntimeError(
            f"AirROI unavailable and no cache found for {neighbourhood}. Cannot proceed."
        )
