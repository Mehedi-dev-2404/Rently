import os


def notify_slack(
    channel_id: str,
    property_name: str,
    suggested_price: float,
    confidence: str,
    reasoning: str,
) -> dict:
    message = (
        f"*Price recommendation: {property_name}*\n"
        f"Recommended nightly rate: £{suggested_price:.0f}\n"
        f"Confidence: {confidence}\n\n"
        f"_{reasoning}_"
    )

    if os.environ.get("MOCK_MODE", "").lower() == "true":
        print(f"[MOCK] Slack message to {channel_id}:\n{message}")
        return {"ok": True, "mock": True, "message": message}

    import requests
    from config import settings

    response = requests.post(
        "https://slack.com/api/chat.postMessage",
        headers={
            "Authorization": f"Bearer {settings.SLACK_BOT_TOKEN}",
            "Content-Type": "application/json",
        },
        json={"channel": channel_id, "text": message},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Slack API error: {data.get('error')}")
    return data
