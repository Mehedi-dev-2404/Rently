from fastapi import FastAPI
from routers import slack

app = FastAPI(title="Rately")

app.include_router(slack.router)


@app.get("/health")
def health():
    return {"status": "ok"}
