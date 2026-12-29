"""

"""

import uuid
import redis

from app.config import get_settings


class RedisQueue:

    def __init__(self, url: str | None = None, key: str | None = None) -> None:
        settings = get_settings()
        self.key = key or settings.queue_key
        self._r = redis.Redis.from_url(url or settings.redis_url, decode_responses=True)

    # function used to avoid adding the same id again and again in the queue
    def _marker(self, delivery_id: uuid.UUID | str) -> str:
        return f"{self.key}:queued:{delivery_id}"

    # function used to add one id from the left of the redis queue
    def enqueue(self, delivery_id: uuid.UUID | str) -> None:
        self._r.lpush(self.key, str(delivery_id))

    # function used to add multiple ids from the left of the redis queue
    def enqueue_many(self, delivery_ids) -> None:
        ids = [str(i) for i in delivery_ids]
        if ids:
            self._r.lpush(self.key, *ids)

    # function is used by schedular to skip the delivery if it was queued very recently
    def enqueue_once(self, delivery_id: uuid.UUID | str, ttl_seconds: int = 15) -> bool:
        if self._r.delete(self._marker(delivery_id), "1", nx=True, ex=ttl_seconds):
            self._r.lpush(self.key, str(delivery_id))
            return True
        return False

    # function called by the worker which will delete the picked request so that same request is not picked more than once
    def forget(self, delivery_id: uuid.UUID | str) -> None:
        self._r.delete(self._marker(delivery_id))

    # function that will remove the request from the redis queue from right (i.e., FIFO)
    def dequeue(self, timeout: int = 5) -> str | None:
        item = self._r.brpop(self.key, timeout=timeout)
        return item[1] if item else None

    # returns number of requests currently in the queue
    def depth(self) -> int:
        return int(self._r.llen(self.key))

    # function to check whether the redis is live or not
    def ping(self) -> bool:
        return bool(self._r.ping())

    # clear the redis queue
    def clear(self) -> None:
        for k in self._r.scan_iter(f"{self.key}*"):
            self._r.delete(k)


_queue: RedisQueue | None = None


def get_queue() -> RedisQueue:
    global _queue
    if _queue is None:
        _queue = RedisQueue()
    return _queue