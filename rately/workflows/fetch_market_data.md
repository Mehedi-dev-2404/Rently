# Workflow: fetch_market_data

## Objective
Fetch occupancy rate, average daily rate, and demand signals for a London
neighbourhood from the AirROI API.

## Inputs
| Field         | Type   | Required | Default  | Description                        |
|--------------|--------|----------|----------|------------------------------------|
| neighbourhood | string | yes      | —        | e.g. "Hackney", "Shoreditch"       |
| city          | string | no       | "London" | Target city                        |

## Tool
`tools/fetch_market_data.py`

## Output
```json
{
  "occupancy_rate": 0.78,
  "avg_daily_rate": 142.00,
  "demand_level": "high",
  "seasonality_note": "Peak summer demand — rates typically 15% above baseline"
}
```

| Field             | Type   | Description                                         |
|------------------|--------|-----------------------------------------------------|
| occupancy_rate   | float  | 0–1 occupancy for the neighbourhood                 |
| avg_daily_rate   | float  | Average nightly rate in GBP                         |
| demand_level     | string | `low` / `medium` / `high`                           |
| seasonality_note | string | Human-readable note on current seasonal conditions  |

## Steps

### 1. Call AirROI API
- Endpoint: `GET /market-data`
- Params: `neighbourhood`, `city`
- Auth: `AIRROI_API_KEY` from config

### 2. Parse and validate response
- Confirm all four output fields are present
- Return structured JSON

### 3. Cache result
- Write response to `.tmp/market_{neighbourhood}.json`
- Overwrite any existing cache entry

---

## Edge Cases

| Scenario              | Behaviour                                                                 |
|----------------------|---------------------------------------------------------------------------|
| Rate limited (429)   | Wait 2 seconds, retry once. If still rate limited, raise an error        |
| Unknown neighbourhood | Retry with a broader area (e.g. "Hackney" → "East London"). Log the fallback |
| API down / timeout   | Raise error; let caller decide whether to use cached data                |
| Missing fields       | Raise a validation error with the field name(s) missing                  |
