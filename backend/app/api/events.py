import logging

from fastapi import APIRouter, Depends
from redis.exceptions import RedisError
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_session
from app.job_queue import RedisQueue, get_queue
from app.models import Delivery, Endpoint, Event
from app.schemas import EventAccepted, EventCreate

log = logging.getLogger("eventflow.api")
router = APIRouter(prefix="/v1/events", tags=["events"])


@router.post("/create", response_model=EventAccepted, status_code=202)
def create_event(body: EventCreate, session: Session = Depends(get_session), queue: RedisQueue = Depends(get_queue)):
    settings = get_settings()

    event = Event(type=body.type, payload=body.payload)
    session.add(event)
    session.flush()

    endpoints = session.scalars(
        select(Endpoint).where(
            Endpoint.active.is_(True), or_(Endpoint.event_types.any("*"), Endpoint.event_types.any(body.type)),
        )
    ).all()

    deliveries = [
        Delivery(
            event_id=event.id,
            endpoint_id=endpoint.id,
            status="pending",
            max_attempts=settings.default_max_attempts
        )
        for endpoint in endpoints
    ]

    session.add_all(deliveries)
    session.commit()

    delivery_ids = [d.id for d in deliveries]

    try:
        queue.enqueue_many(delivery_ids)
    except RedisError:
        log.exception("Could not enqueue deliveries; scheduler will recover them")

    return EventAccepted(event_id=event.id, delivery_ids=delivery_ids)


