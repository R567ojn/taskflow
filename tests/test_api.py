from unittest.mock import MagicMock

from fastapi.testclient import TestClient

import src.main as main


def test_healthz_does_not_touch_the_database():
    main.pool = MagicMock()
    main.pool.getconn.side_effect = AssertionError("liveness must not use the DB")
    assert TestClient(main.app).get("/healthz").status_code == 200


def test_readyz_fails_closed_when_db_unavailable():
    main.pool = MagicMock()
    main.pool.getconn.side_effect = Exception("connection refused")
    assert TestClient(main.app).get("/readyz").status_code == 503


def _fake_pool(rows=None, new_id=1):
    cur = MagicMock()
    cur.fetchall.return_value = rows or []
    cur.fetchone.return_value = (new_id,)
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value = cur
    pool = MagicMock()
    pool.getconn.return_value = conn
    return pool, cur


def test_list_tasks_filters_by_done():
    main.pool, cur = _fake_pool(rows=[(1, "a", False)])
    resp = TestClient(main.app).get("/tasks?done=false")
    assert resp.status_code == 200
    assert resp.json() == [{"id": 1, "title": "a", "done": False}]
    assert "WHERE done" in cur.execute.call_args[0][0]


def test_create_task_returns_201():
    main.pool, _ = _fake_pool(new_id=7)
    resp = TestClient(main.app).post("/tasks", json={"title": "x"})
    assert resp.status_code == 201
    assert resp.json()["id"] == 7


def test_readyz_ok_when_db_up():
    main.pool, _ = _fake_pool()
    assert TestClient(main.app).get("/readyz").status_code == 200


def test_complete_endpoint_enqueues_message():
    main.rq = MagicMock()
    resp = TestClient(main.app).post("/tasks/5/complete")
    assert resp.status_code == 202
    assert "tasks:complete" in main.rq.rpush.call_args[0]
