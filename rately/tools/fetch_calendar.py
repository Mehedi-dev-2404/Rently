import os
from datetime import date, timedelta


def fetch_calendar(ical_url: str) -> dict:
    if os.environ.get("MOCK_MODE", "").lower() == "true":
        today = date.today()
        booked_dates = [str(today + timedelta(days=i)) for i in range(3, 6)]
        available_dates = [str(today + timedelta(days=i)) for i in range(0, 30) if i not in range(3, 6)]
        return {
            "booked_dates": booked_dates,
            "available_dates_next_30_days": available_dates,
            "gap_nights": 2,
            "calendar_unavailable": False,
        }

    import requests
    from icalendar import Calendar

    try:
        response = requests.get(ical_url, timeout=10)
        response.raise_for_status()
        cal = Calendar.from_ical(response.text)

        booked_dates = []
        today = date.today()
        window_end = today + timedelta(days=30)

        for component in cal.walk():
            if component.name == "VEVENT":
                start = component.get("dtstart").dt
                end = component.get("dtend").dt
                if hasattr(start, "date"):
                    start = start.date()
                if hasattr(end, "date"):
                    end = end.date()
                current = start
                while current < end:
                    if today <= current <= window_end:
                        booked_dates.append(str(current))
                    current += timedelta(days=1)

        booked_set = set(booked_dates)
        available_dates = [
            str(today + timedelta(days=i))
            for i in range(30)
            if str(today + timedelta(days=i)) not in booked_set
        ]

        return {
            "booked_dates": booked_dates,
            "available_dates_next_30_days": available_dates,
            "gap_nights": max(0, len(available_dates) - len(booked_dates)),
            "calendar_unavailable": False,
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "booked_dates": [],
            "available_dates_next_30_days": [],
            "gap_nights": 0,
            "calendar_unavailable": True,
            "error": str(e),
        }


if __name__ == "__main__":
    import sys
    import json

    if len(sys.argv) < 2:
        print("Usage: python tools/fetch_calendar.py <ical_url>")
        sys.exit(1)

    result = fetch_calendar(sys.argv[1])
    print(json.dumps(result, indent=2))
