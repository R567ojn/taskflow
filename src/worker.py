import json
import logging
import os
from contextlib import closing

import psycopg2
import redis

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO").upper(), format="%(message)s")
log = logging.getLogger("worker")

MAX_ATTEMPTS = 3
QUEUE = "tasks:complete"
DEAD = "tasks:dead"


def get_redis():
    return redis.Redis.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))


def process(payload: dict) -> None:
    with closing(psycopg2.connect(os.environ["DATABASE_URL"])) as conn:
        with conn, conn.cursor() as cur:
            cur.execute("UPDATE tasks SET done = true WHERE id = %s", (payload["id"],))
    log.info(json.dumps({"event": "task_completed", "id": payload["id"]}))


def handle(r, raw: bytes) -> None:
    """Process one message. Retry up to MAX_ATTEMPTS, then dead-letter. Never drop."""
    try:
        payload = json.loads(raw)
        process(payload)
    except Exception as exc:
        try:
            attempts = json.loads(raw).get("attempts", 0) + 1
            body = dict(json.loads(raw), attempts=attempts)
        except Exception:  # unparseable: retrying can never help
            attempts, body = MAX_ATTEMPTS, None
        log.error(
            json.dumps(
                {"event": "task_failed", "attempts": attempts, "error": str(exc)[:200]}
            )
        )
        if attempts >= MAX_ATTEMPTS:
            r.rpush(DEAD, raw if body is None else json.dumps(body))
        else:
            r.rpush(QUEUE, json.dumps(body))


if __name__ == "__main__":
    r = get_redis()
    log.info(json.dumps({"event": "worker_started"}))
    while True:
        item = r.blpop(QUEUE, timeout=5)  # bounded wait, not a busy loop
        if item:
            handle(r, item[1])
