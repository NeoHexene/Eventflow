import uuid

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Text,
    UniqueConstraint,
    func,
    text
)

from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

settings = get_settings()


class Base(DeclarativeBase):
    pass


class Endpoint(Base):
    __tablename__ = "endpoints"


class Event(Base):
    __tablename__ = "events"


class Delivery(Base):
    __tablename__ = "deliveries"


class DeliveryAttempt(Base):
    __tablename__ = "delivery_attempts"