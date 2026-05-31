"""
fetch_market_data.py
Fetches short-term rental market data for a neighbourhood via the AirROI API.

Usage:
    python tools/fetch_market_data.py <neighbourhood> [city]

Or import and call fetch_market_data(neighbourhood, city) directly.

Environment variables:
    MOCK_MODE      - Set to "True" to return mock data without calling any real API.
    AIRROI_API_KEY - AirROI API key (required when MOCK_MODE is not True).
"""

import json
import os
import sys
import urllib.parse
import urllib.request


def _mock_response(neighbourhood: str, city: str) -> dict:
    return {
        "neighbourhood": neighbourhood,
        "city": city,
        "occupancy_rate": 0.78,
        "avg_daily_rate": 165,
        "demand_level": "high",
        "seasonality_note": "Summer peak approaching",
    }


def fetch_market_data(neighbourhood: str, city: str = "London") -> dict:
    if os.environ.get("MOCK_MODE", "False").strip().lower() in ("true", "1", "yes"):
        return _mock_response(neighbourhood, city)

    api_key = os.environ.get("AIRROI_API_KEY")
    if not api_key:
        raise EnvironmentError("AIRROI_API_KEY is not set in the environment.")

    params = urllib.parse.urlencode(
        {"neighbourhood": neighbourhood, "city": city, "api_key": api_key}
    )
    url = f"https://api.airroi.io/v1/market?{params}"

    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())

    return {
        "neighbourhood": neighbourhood,
        "city": city,
        "occupancy_rate": data["occupancy_rate"],
        "avg_daily_rate": data["avg_daily_rate"],
        "demand_level": data["demand_level"],
        "seasonality_note": data.get("seasonality_note", ""),
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(
            "Usage: python tools/fetch_market_data.py <neighbourhood> [city]",
            file=sys.stderr,
        )
        sys.exit(1)

    neighbourhood_arg = sys.argv[1]
    city_arg = sys.argv[2] if len(sys.argv) > 2 else "London"

    result = fetch_market_data(neighbourhood_arg, city_arg)
    print(json.dumps(result, indent=2))
