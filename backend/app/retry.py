""" Retry functionality: which failures are retried, and how long to wait.
attempts_made is the number of attempts completed so far (1-based indexing after the first try).
"""

import random

# Failures that retrying cannot fix
NON_RETRYABLE_STATUS = frozenset({400, 401, 403})

# Wait before attempt N + 1, indexed by attempts_made (index 0 = before the first attempt)
SCHEDULES = {
    "normal": [0, 60, 120, 600, 1800, 7200, 21600, 54000], # 0m, 1m, 2m, 10m, 30m, 2h, 6h, 15h
    "fast": [0, 1, 2, 4, 8, 16, 32, 32]
}

# +/- 30%, so the retries after an outage don't all lineup at same instant
JITTER = 0.3

# status code is none when the api is timedout

def is_success(status_code: int | None) -> bool:
    return status_code is not None and 200 <= status_code < 300


def is_retryable(status_code: int | None) -> bool:
    if status_code is None:
        return True
    return status_code not in NON_RETRYABLE_STATUS


def backoff_seconds(attempts_made: int, mode: str, rng: random.Random = random) -> float:
    schedule = SCHEDULES[mode]
    base = schedule[min(attempts_made, len(schedule) - 1)]
    return base * rng.uniform(1 - JITTER, 1 + JITTER)


def next_state(status_code: int | None, attempts_made: int, max_attempts: int, mode: str, rng: random.Random = random) -> tuple[str, float | None]:
    if is_success(status_code):
        return "succeeded", None

    if not is_retryable(status_code) or attempts_made >= max_attempts:
        return "dead_letter", None

    return "retrying", backoff_seconds(attempts_made, mode, rng)