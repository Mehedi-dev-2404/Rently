import os


def analyse_pricing(
    property_name: str,
    neighbourhood: str,
    bedrooms: int,
    market_data: dict,
    calendar_data: dict,
) -> dict:
    if os.environ.get("MOCK_MODE", "").lower() == "true":
        base = market_data.get("avg_daily_rate", 110.0)
        suggested = round(base * (1 + (bedrooms - 1) * 0.15), 2)
        return {
            "suggested_price": suggested,
            "confidence": "high",
            "reasoning": (
                f"Mock analysis for {property_name}: {neighbourhood} ADR is £{base:.0f}, "
                f"adjusted to £{suggested:.0f} for {bedrooms} bed. "
                f"Demand is {market_data.get('demand_level', 'medium')}. "
                f"{market_data.get('seasonality_note', '')}"
            ),
        }

    import anthropic
    from config import settings

    available_count = len(calendar_data.get("available_dates_next_30_days", []))
    booked_count = len(calendar_data.get("booked_dates", []))
    gap_nights = calendar_data.get("gap_nights", 0)
    calendar_unavailable = calendar_data.get("calendar_unavailable", False)
    using_cached = market_data.get("using_cached_data", False)

    prompt = f"""You are a short-term rental pricing expert for London properties.

Property: {property_name}
Neighbourhood: {neighbourhood}
Bedrooms: {bedrooms}

Market data:
- Occupancy rate: {market_data['occupancy_rate'] * 100:.0f}%
- Average daily rate: £{market_data['avg_daily_rate']:.0f}
- Demand level: {market_data['demand_level']}
- Seasonality: {market_data['seasonality_note']}

Calendar data (next 30 days):
- Available nights: {available_count}
- Booked nights: {booked_count}
- Gap nights: {gap_nights}
- Calendar unavailable: {calendar_unavailable}
- Using cached market data: {using_cached}

Recommend a nightly price in GBP. Be concise.
Respond in this exact format:
PRICE: <number>
CONFIDENCE: <high|medium|low>
REASONING: <one sentence>"""

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )

    text = message.content[0].text.strip()
    lines = {line.split(":")[0].strip(): ":".join(line.split(":")[1:]).strip() for line in text.splitlines() if ":" in line}

    return {
        "suggested_price": float(lines.get("PRICE", market_data["avg_daily_rate"])),
        "confidence": lines.get("CONFIDENCE", "medium").lower(),
        "reasoning": lines.get("REASONING", "No reasoning provided."),
    }
