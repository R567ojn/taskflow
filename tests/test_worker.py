import json
from unittest.mock import MagicMock, patch

from src import worker


def test_poison_message_is_dead_lettered_not_dropped():
    r = MagicMock()
    worker.handle(r, b"this is not json")
    assert r.rpush.call_args[0][0] == worker.DEAD


def test_failed_message_is_retried_then_dead_lettered():
    r = MagicMock()
    with patch.object(worker, "process", side_effect=RuntimeError("db down")):
        worker.handle(r, json.dumps({"id": 1}).encode())
        assert r.rpush.call_args[0][0] == worker.QUEUE  # retried
        worker.handle(r, json.dumps({"id": 1, "attempts": 2}).encode())
        assert r.rpush.call_args[0][0] == worker.DEAD  # third failure
