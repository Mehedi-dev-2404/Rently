"""
notify_slack.py
Posts a price recommendation message to a Slack channel.

Usage:
    python tools/notify_slack.py \
        --channel_id C0123456789 \
        --property_name "Shoreditch Loft" \
        --suggested_price 185 \
        --confidence "High" \
        --reasoning "Demand is strong and availability is tight heading into summer."

Or import and call notify_slack(...) directly.

Environment variables:
    MOCK_MODE        - Set to "True" to print the message to console instead of posting.
    SLACK_BOT_TOKEN  - Slack bot token (required when MOCK_MODE is not True).
"""

import argparse
import json
import os
import sys
import urllib.request


def _build_message(
    property_name: str,
    suggested_price: int,
    confidence: str,
    reasoning: str,
) -> str:
    return (
        f":house: *{property_name} \u2014 Price Recommendation*\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        f"*Suggested Price:* \u00a3{suggested_price} / night\n"
        f"*Confidence:* {confidence}\n"
        f"\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        f"*Why:* {reasoning}"
    )


def notify_slack(
    channel_id: str,
    property_name: str,
    suggested_price: int,
    confidence: str,
    reasoning: str,
) -> dict:
    message = _build_message(property_name, suggested_price, confidence, reasoning)

    if os.environ.get("MOCK_MODE", "False").strip().lower() in ("true", "1", "yes"):
        print(message)
        return {"success": True, "ts": "mock"}

    token = os.environ.get("SLACK_BOT_TOKEN")
    if not token:
        raise EnvironmentError("SLACK_BOT_TOKEN is not set in the environment.")

    payload = json.dumps(
        {"channel": channel_id, "text": message}
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://slack.com/api/chat.postMessage",
        data=payload,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )

    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())

    if not data.get("ok"):
        raise RuntimeError(f"Slack API error: {data.get('error', 'unknown')}")

    return {"success": True, "ts": data.get("ts", "")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Post a price recommendation to Slack.")
    parser.add_argument("--channel_id", required=True)
    parser.add_argument("--property_name", required=True)
    parser.add_argument("--suggested_price", type=int, required=True)
    parser.add_argument("--confidence", required=True)
    parser.add_argument("--reasoning", required=True)
    args = parser.parse_args()

    result = notify_slack(
        channel_id=args.channel_id,
        property_name=args.property_name,
        suggested_price=args.suggested_price,
        confidence=args.confidence,
        reasoning=args.reasoning,
    )
    print(json.dumps(result, indent=2))
