# Workflow: price_property

## Objective
Given a property, return a nightly price recommendation posted to Slack.

## Inputs
| Field           | Type   | Required | Description                        |
|----------------|--------|----------|------------------------------------|
| property_name  | string | yes      | Human-readable name of the listing |
| ical_url       | string | yes      | Airbnb iCal feed URL               |
| neighbourhood  | string | yes      | London neighbourhood (e.g. Hackney)|
| bedrooms       | int    | yes      | Number of bedrooms                 |

## Steps

### 1. Fetch Calendar
**Tool:** `tools/fetch_calendar.py`
**Input:** `ical_url`
**Output:** `booked_dates`, `available_dates_next_30_days`, `gap_nights`

> Edge case: If the iCal URL is unreachable, skip this step, set a flag
> `calendar_unavailable = True`, and continue with market data only.

---

### 2. Fetch Market Data
**Tool:** `tools/fetch_market_data.py`
**Input:** `neighbourhood`, `city = "London"`
**Output:** `occupancy_rate`, `avg_daily_rate`, `demand_level`, `seasonality_note`

> Edge case: If AirROI is down, check `.tmp/market_{neighbourhood}.json` for
> cached data. If cache exists, load it and set `using_cached_data = True`.
> If no cache exists, abort and notify Slack with a clear error.

---

### 3. Analyse Pricing
**Tool:** `tools/analyse_pricing.py`
**Input:** output from steps 1 and 2, plus `property_name`, `bedrooms`,
`calendar_unavailable`, `using_cached_data`
**Output:** `recommended_price`, `reasoning`, `confidence` (high/medium/low)

Claude reasons over:
- Current availability gaps (if calendar data available)
- Neighbourhood ADR and occupancy trends
- Demand level and seasonality
- Bedroom count as a price anchor

---

### 4. Notify Slack
**Tool:** `tools/notify_slack.py`
**Input:** all outputs from step 3, plus any flags set above
**Output:** Slack message posted to configured webhook

Message includes:
- Property name and recommended nightly price
- One-line reasoning summary
- Confidence level
- Warning banner if `calendar_unavailable = True`
- Warning banner if `using_cached_data = True`

---

## Edge Cases

| Scenario                  | Behaviour                                                                 |
|--------------------------|---------------------------------------------------------------------------|
| AirROI down              | Use `.tmp/market_{neighbourhood}.json` cache; flag in Slack message       |
| iCal unreachable         | Proceed with market data only; flag in Slack message                      |
| No cache and AirROI down | Abort workflow; post clear error to Slack                                 |
| Property not found       | Return a clear error message to Slack; do not post a price recommendation |

## Output (Slack message shape)
```
*Price recommendation: {property_name}*
Recommended nightly rate: £{recommended_price}
Confidence: {confidence}

_{reasoning}_

⚠️ Note: {flags if any}
```
