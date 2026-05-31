from fastapi import APIRouter, BackgroundTasks, Form

from tools.fetch_calendar import fetch_calendar
from tools.fetch_market_data import fetch_market_data
from tools.analyse_pricing import analyse_pricing
from tools.notify_slack import notify_slack

router = APIRouter(prefix="/webhooks", tags=["slack"])

PROPERTIES = {
    "test-property": {
        "ical_url": "https://www.airbnb.com/calendar/ical/35379779.ics?t=c55228e6b25c465da4a3a0172fb29141",
        "neighbourhood": "London",
        "bedrooms": 2
    }
}

async def run_pricing_pipeline(
    channel_id: str,
    property_name: str,
    ical_url: str,
    neighbourhood: str,
    bedrooms: int,
):
    calendar_data = fetch_calendar(ical_url)
    market_data = fetch_market_data(neighbourhood)
    result = analyse_pricing(property_name, neighbourhood, bedrooms, market_data, calendar_data)
    notify_slack(
        channel_id=channel_id,
        property_name=property_name,
        suggested_price=result["suggested_price"],
        confidence=result["confidence"],
        reasoning=result["reasoning"],
    )


@router.post("/slack")
async def slack_slash_command(
    background_tasks: BackgroundTasks,
    command: str = Form(...),
    text: str = Form(default=""),
    channel_id: str = Form(...),
    user_name: str = Form(...),
):
    property_name = text.strip().lower()

    if property_name not in PROPERTIES:
        return {
            "response_type": "ephemeral",
            "text": f"Property *{text.strip()}* not found. Available properties: {', '.join(PROPERTIES.keys())}",
        }

    prop = PROPERTIES[property_name]

    background_tasks.add_task(
        run_pricing_pipeline,
        channel_id=channel_id,
        property_name=property_name,
        ical_url=prop["ical_url"],
        neighbourhood=prop["neighbourhood"],
        bedrooms=prop["bedrooms"],
    )

    return {
        "response_type": "ephemeral",
        "text": f"Analysing {property_name}...",
    }
