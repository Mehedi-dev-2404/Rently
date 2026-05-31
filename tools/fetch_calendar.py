"""
fetch_calendar.py
Fetches and parses an iCal feed to extract booked date ranges and availability.

Usage:
    python tools/fetch_calendar.py <ical_url>

Or import and call fetch_calendar(ical_url) directly.

Environment variables:
    MOCK_MODE  - Set to "True" to return mock data without calling any real API.
"""

import json
import os
import sys
from datetime import date, datetime, timedelta


def _mock_response() -> dict:
    today = date.today()
    booked_dates = [
        {
            "summary": "BLOCKED",
            "start": (today + timedelta(days=3)).isoformat(),
            "end": (today + timedelta(days=6)).isoformat(),
        },
        {
            "summary": "Reservation",
            "start": (today + timedelta(days=10)).isoformat(),
            "end": (today + timedelta(days=14)).isoformat(),
        },
        {
            "summary": "Reservation",
            "start": (today + timedelta(days=22)).isoformat(),
            "end": (today + timedelta(days=25)).isoformat(),
        },
    ]

    booked_set = set()
    for b in booked_dates:
        d = date.fromisoformat(b["start"])
        end = date.fromisoformat(b["end"])
        while d < end:
            booked_set.add(d.isoformat())
            d += timedelta(days=1)

    available_dates = []
    for i in range(30):
        d = today + timedelta(days=i)
        if d.isoformat() not in booked_set:
            available_dates.append(d.isoformat())

    return {
        "booked_dates": booked_dates,
        "available_dates_next_30_days": available_dates[:18],
        "gap_nights": 4,
    }


def fetch_calendar(ical_url: str) -> dict:
    if os.environ.get("MOCK_MODE", "False").strip().lower() in ("true", "1", "yes"):
        return _mock_response()

    try:
        import urllib.request
        from icalendar import Calendar
    except ImportError as e:
        raise ImportError(
            "Missing dependency. Install with: pip install icalendar"
        ) from e

    with urllib.request.urlopen(ical_url) as response:
        raw = response.read()

    cal = Calendar.from_ical(raw)
    today = date.today()
    window_end = today + timedelta(days=30)

    booked_dates = []
    booked_set = set()

    for component in cal.walk():
        if component.name != "VEVENT":
            continue

        dtstart = component.get("DTSTART")
        dtend = component.get("DTEND")
        summary = str(component.get("SUMMARY", ""))

        if not dtstart or not dtend:
            continue

        start = dtstart.dt
        end = dtend.dt

        # Normalise to date objects
        if isinstance(start, datetime):
            start = start.date()
        if isinstance(end, datetime):
            end = end.date()

        booked_dates.append(
            {
                "summary": summary,
                "start": start.isoformat(),
                "end": end.isoformat(),
            }
        )

        d = start
        while d < end:
            booked_set.add(d.isoformat())
            d += timedelta(days=1)

    available_dates = []
    d = today
    while d < window_end:
        if d.isoformat() not in booked_set:
            available_dates.append(d.isoformat())
        d += timedelta(days=1)

    # Calculate gap nights: consecutive available stretches between bookings
    booked_sorted = sorted(booked_dates, key=lambda x: x["start"])
    gap_nights = 0
    for i in range(1, len(booked_sorted)):
        prev_end = date.fromisoformat(booked_sorted[i - 1]["end"])
        next_start = date.fromisoformat(booked_sorted[i]["start"])
        gap = (next_start - prev_end).days
        if 1 <= gap <= 3:
            gap_nights += gap

    return {
        "booked_dates": booked_dates,
        "available_dates_next_30_days": available_dates,
        "gap_nights": gap_nights,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python tools/fetch_calendar.py <ical_url>", file=sys.stderr)
        sys.exit(1)

    result = fetch_calendar(sys.argv[1])
    print(json.dumps(result, indent=2))
