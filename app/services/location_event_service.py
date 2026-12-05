import asyncio
from datetime import datetime, timedelta
import json
import logging

from aiokafka import AIOKafkaProducer
from sqlalchemy import delete, select

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.employee_location import EmployeeLocationOutbox, EmployeeLocationSample

logger = logging.getLogger(__name__)


class LocationEventPublisher:
    def __init__(self):
        self._producer: AIOKafkaProducer | None = None
        self._start_lock = asyncio.Lock()

    @property
    def started(self) -> bool:
        return self._producer is not None

    async def _ensure_producer(self) -> AIOKafkaProducer:
        if self._producer is not None:
            return self._producer

        async with self._start_lock:
            if self._producer is None:
                producer = AIOKafkaProducer(
                    bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                    client_id="hrms-location-publisher",
                )
                try:
                    await producer.start()
                except Exception:
                    await producer.stop()
                    raise
                self._producer = producer
        return self._producer

    async def publish_pending(self) -> int:
        if not settings.KAFKA_BOOTSTRAP_SERVERS:
            return 0

        async with SessionLocal() as session:
            producer = await self._ensure_producer()
            events = (
                await session.execute(
                    select(EmployeeLocationOutbox)
                    .where(EmployeeLocationOutbox.payload.is_not(None))
                    .order_by(EmployeeLocationOutbox.id)
                    .limit(100)
                )
            ).scalars().all()

            published = 0
            for event in events:
                try:
                    await producer.send_and_wait(
                        settings.KAFKA_LOCATION_TOPIC,
                        json.dumps(event.payload).encode("utf-8"),
                        key=str(event.user_id).encode("utf-8"),
                    )
                except Exception as exc:
                    event.attempts += 1
                    event.last_error = f"Kafka publish failed: {type(exc).__name__}"
                    await session.commit()
                    raise
                session.delete(event)
                published += 1

            await session.commit()
        return published

    async def cleanup_expired(self) -> None:
        now = datetime.utcnow()
        async with SessionLocal() as session:
            await session.execute(
                delete(EmployeeLocationSample).where(
                    EmployeeLocationSample.captured_at < now - timedelta(minutes=75)
                )
            )
            await session.execute(
                delete(EmployeeLocationOutbox).where(
                    EmployeeLocationOutbox.created_at < now - timedelta(hours=24)
                )
            )
            await session.commit()

    async def close(self) -> None:
        if self._producer is not None:
            await self._producer.stop()
            self._producer = None


location_event_publisher = LocationEventPublisher()
