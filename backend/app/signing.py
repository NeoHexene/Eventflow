"""
HMAC signing on the sender side and receiver will verifies it.
signature = HMAC_SHA256(secret, f"{timestamp}." + raw_body)

New timestamp is generated at every attempt, otherwise a retry later would be rejected by receiver's refreshing timestamp
"""

import hashlib
import hmac
import time


def sign(secret: str, timestamp: int | str, raw_body: bytes) -> str:
    signed_payload = f"{timestamp}.".encode() + raw_body
    return hmac.new(secret.encode(), signed_payload, hashlib.sha256).hexdigest()


def build_headers(*, secret: str, event_id: str, attempt_id: str, raw_body: bytes, now: int | None = None) -> dict[str, str]:
    timestamp = int(time.time()) if now is None else now
    return {
        "Content-Type": "application/json",
        "X-EventFlow-Event-Id": event_id,
        "X-EventFlow-Attempt-Id": attempt_id,
        "X-EventFlow-Timestamp": str(timestamp),
        "X-EventFlow-Signature": "v1=" + sign(secret, timestamp, raw_body)
    }