# Workflow: fetch_calendar

## Objective
Fetch an Airbnb iCal feed and return booked and available dates for the
property over the next 30 days.

## Inputs
| Field    | Type   | Required | Description              |
|---------|--------|----------|--------------------------|
| ical_url | string | yes      | Full URL to the iCal feed |

## Tool
`tools/fetch_calendar.py`

## Output
```json
{
  "booked_dates": ["2025-06-01", "2025-06-02", "2025-06-10"],
  "available_dates_next_30_days": ["2025-06-03", "2025-06-04", "..."],
  "gap_nights": 2
}
```

| Field                       | Type         | Description                                                  |
|----------------------------|--------------|--------------------------------------------------------------|
| booked_dates               | list[string] | ISO 8601 dates that are blocked/booked                       |
| available_dates_next_30_days | list[string] | ISO 8601 dates that are open within the next 30 days         |
| gap_nights                 | int          | Shortest gap of consecutive available nights in the window   |

## Steps

### 1. Fetch iCal feed
- HTTP GET `ical_url` with a 10-second timeout
- On failure, return error (see edge cases)

### 2. Parse feed
- Use `icalendar` library to parse the `.ics` content
- Extract all `VEVENT` components with `DTSTART` / `DTEND`

### 3. Classify dates
- Mark dates covered by any VEVENT as `booked`
- Mark all other dates in the next 30 days as `available`

### 4. Calculate gap_nights
- Find the shortest run of consecutive available nights
- If no available nights, set `gap_nights = 0`

---

## Edge Cases

| Scenario       | Behaviour                                                                 |
|---------------|---------------------------------------------------------------------------|
| URL unreachable | Return `{"error": "iCal feed unreachable", "booked_dates": [], "available_dates_next_30_days": [], "gap_nights": 0}` |
| Malformed feed  | Return `{"warning": "Malformed iCal feed", "booked_dates": [], "available_dates_next_30_days": [], "gap_nights": 0}` |
| Empty feed      | Treat all 30 days as available; `gap_nights = 30`                        |
| Expired events only | All 30 days treated as available                                    |
