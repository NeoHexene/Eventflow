import secrets

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Endpoint
from app.schemas import EndpointCreate, EndpointOut

router = APIRouter(prefix="/v1/endpoints", tags=["endpoints"])


@router.post("/create", response_model=EndpointOut, status_code=201)
def create_endpoint(body: EndpointCreate, session: Session = Depends(get_session)):
    endpoint = Endpoint(url=str(body.url), event_types=body.event_types, secret=secrets.token_hex(32)) # 32 random bytes, hex encoded
    session.add(endpoint)
    session.commit()
    return endpoint


@router.get("", response_model=list[EndpointOut])
def list_endpoints(session: Session = Depends(get_session)):
    return session.scalars(select(Endpoint).order_by(Endpoint.created_at.desc())).all()