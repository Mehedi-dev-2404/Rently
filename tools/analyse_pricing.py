"""
analyse_pricing.py
Uses the Anthropic API (claude-sonnet-4-6) to recommend a nightly rental price
based on market data and calendar availability.

Usage:
    python tools/analyse_pricing.py \
        --property_name "Shoreditch Loft" \
        --neighbourhood "Shoreditch" \
        --bedrooms 2 \
        --market_data '{"occupancy_rate": 0.78, ...}' \
        --calendar_data '{"available_dates_next_30_days": [...], ...}'

Or import and call analyse_pricing(...) directly.

Environment variables:
    MOCK_MODE        - Set to "True" to return mock data without calling the API.
    ANTHROPIC_API_KEY - Required when MOCK_MODE is not True.
"""

import argparse
import json
import os
import sys


def _mock_response() -> dict:
    return {
        "suggested_price": 185,
        "confidence": "High",
        "reasoning": "Mock reasoning for testing.",
    }


def analyse_pricing(
    property_name: str,
    neighbourhood: str,
    bedrooms: int,
    market_data: dict,
    calendar_data: dict,
) -> dict:
    if os.environ.get("MOCK_MODE", "False").strip().lower() in ("true", "1", "yes"):
        return _mock_response()

    try:
        import anthropic
    except ImportError as e:
        raise ImportError(
            "Missing dependency. Install with: pip install anthropic"
        ) from e

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError("ANTHROPIC_API_KEY is not set in the environment.")

    client = anthropic.Anthropic(api_key=api_key)

    user_message = (
        f"Property: {property_name}\n"
        f"Neighbourhood: {neighbourhood}\n"
        f"Bedrooms: {bedrooms}\n\n"
        f"Market data:\n{json.dumps(market_data, indent=2)}\n\n"
        f"Calendar data:\n{json.dumps(calendar_data, indent=2)}"
    )

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=(
            "You are Rately, a pricing agent for short-term rental properties in London. "
            "Analyse the market data and calendar availability to recommend a nightly rate. "
            "Be concise and specific. "
            "Return ONLY a JSON object with: suggested_price (int, GBP), "
            "confidence (Low/Medium/High), reasoning (2-3 plain English sentences "
            "explaining why). No markdown, no preamble."
        ),
        messages=[{"role": "user", "content": user_message}],
    )

    raw = message.content[0].text.strip()
    result = json.loads(raw)

    return {
        "suggested_price": int(result["suggested_price"]),
        "confidence": str(result["confidence"]),
        "reasoning": str(result["reasoning"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyse rental pricing with Claude.")
    parser.add_argument("--property_name", required=True)
    parser.add_argument("--neighbourhood", required=True)
    parser.add_argument("--bedrooms", type=int, required=True)
    parser.add_argument(
        "--market_data",
        required=True,
        help="JSON string of market data",
    )
    parser.add_argument(
        "--calendar_data",
        required=True,
        help="JSON string of calendar data",
    )
    args = parser.parse_args()

    try:
        market = json.loads(args.market_data)
        calendar = json.loads(args.calendar_data)
    except json.JSONDecodeError as e:
        print(f"Invalid JSON input: {e}", file=sys.stderr)
        sys.exit(1)

    result = analyse_pricing(
        property_name=args.property_name,
        neighbourhood=args.neighbourhood,
        bedrooms=args.bedrooms,
        market_data=market,
        calendar_data=calendar,
    )
    print(json.dumps(result, indent=2))
