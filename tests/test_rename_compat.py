from contextlib import contextmanager
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

import src.main as main


def fake_cursor(captured, rows=None):
    @contextmanager
    def cursor():
        cur = MagicMock()
        cur.fetchone.return_value = (1,)
        cur.fetchall.return_value = rows or []
        cur.execute.side_effect = lambda sql, params=(): captured.append((sql, params))
        yield cur

    return cursor


def test_create_task_writes_name_and_not_title(monkeypatch):
    captured = []
    monkeypatch.setattr(main, "cursor", fake_cursor(captured))
    response = TestClient(main.app).post("/tasks", json={"title": "write docs"})
    assert response.status_code == 201
    sql, params = captured[0]
    assert "(name, done)" in sql and "title" not in sql
    assert params == ("write docs", False)


def test_list_reads_name_and_keeps_the_api_field_called_title(monkeypatch):
    captured = []
    monkeypatch.setattr(main, "cursor", fake_cursor(captured, rows=[(1, "a", False)]))
    response = TestClient(main.app).get("/tasks")
    assert response.json() == [{"id": 1, "title": "a", "done": False}]
    assert "SELECT id, name, done" in captured[0][0]
