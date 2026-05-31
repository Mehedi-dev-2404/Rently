import os
import sys
from pathlib import Path

os.environ["MOCK_MODE"] = "True"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.fetch_calendar import fetch_calendar
from tools.fetch_market_data import fetch_market_data
from tools.analyse_pricing import analyse_pricing
from tools.notify_slack import notify_slack

FAKE_ICAL_URL = "https://fake.ical/shoreditch-2bed.ics"
FAKE_PROPERTY = "shoreditch-2bed"
FAKE_NEIGHBOURHOOD = "Shoreditch"
FAKE_BEDROOMS = 2
FAKE_CHANNEL = "C12345678"


def run_tests():
    print("--- fetch_calendar ---")
    calendar_data = fetch_calendar(FAKE_ICAL_URL)
    print(calendar_data)

    print("\n--- fetch_market_data ---")
    market_data = fetch_market_data(FAKE_NEIGHBOURHOOD)
    print(market_data)

    print("\n--- analyse_pricing ---")
    result = analyse_pricing(
        FAKE_PROPERTY,
        FAKE_NEIGHBOURHOOD,
        FAKE_BEDROOMS,
        market_data,
        calendar_data,
    )
    print(result)

    print("\n--- notify_slack ---")
    notify_result = notify_slack(
        channel_id=FAKE_CHANNEL,
        property_name=FAKE_PROPERTY,
        suggested_price=result["suggested_price"],
        confidence=result["confidence"],
        reasoning=result["reasoning"],
    )
    print(notify_result)

    print("\nAll mock tests passed")


if __name__ == "__main__":
    run_tests()
