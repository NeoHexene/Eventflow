import hashlib
import hmac
import random

from app.retry import SCHEDULES, backoff_seconds, is_retryable, next_state
from app.signing import build_headers, sign


def test_non_retryable_statuses():
    assert not is_retryable(400) and not is_retryable(401) and not is_retryable(403)
    for code in (404, 408, 429, 500, 502, 503, None):  # None = timeout / connection error
        assert is_retryable(code)


def test_backoff_stays_within_jitter_bounds():
    for attempts_made, base in enumerate(SCHEDULES["normal"]):
        for _ in range(200):
            delay = backoff_seconds(attempts_made, "normal")
            assert base * 0.7 <= delay <= base * 1.3


def test_next_state_transitions():
    rng = random.Random(1)
    assert next_state(200, 1, 8, "fast", rng) == ("succeeded", None)
    assert next_state(500, 1, 8, "fast", rng)[0] == "retrying"
    assert next_state(None, 3, 8, "fast", rng)[0] == "retrying"
    assert next_state(401, 1, 8, "fast", rng) == ("dead_letter", None)
    assert next_state(500, 8, 8, "fast", rng) == ("dead_letter", None)  # attempts exhausted


def test_eight_attempt_window_is_about_a_day():
    waits = SCHEDULES["normal"]
    assert len(waits) == 8
    assert 23 * 3600 < sum(waits) < 24 * 3600


def test_signature_matches_documented_scheme():
    body = b'{"a":1}'
    expected = hmac.new(b"s3cret", b"1700000000." + body, hashlib.sha256).hexdigest()
    assert sign("s3cret", 1700000000, body) == expected


def test_each_attempt_gets_fresh_timestamp_and_distinct_ids():
    a = build_headers(secret="s", event_id="e", attempt_id="a1", raw_body=b"{}", now=100)
    b = build_headers(secret="s", event_id="e", attempt_id="a2", raw_body=b"{}", now=200)
    assert a["X-EventFlow-Event-Id"] == b["X-EventFlow-Event-Id"]  # stable
    assert a["X-EventFlow-Attempt-Id"] != b["X-EventFlow-Attempt-Id"]  # per attempt
    assert a["X-EventFlow-Signature"] != b["X-EventFlow-Signature"]  # timestamp is signed