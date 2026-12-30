import logging

from fastapi import FastAPI

from app.api import endpoints, events, health

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI(title="Eventflow", description="Reliable webhook delivery")

app.include_router(health.router)
app.include_router(endpoints.router)
app.include_router(events.router)