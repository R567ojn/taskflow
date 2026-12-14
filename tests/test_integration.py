import importlib
import json

import pytest
from fastapi.testclient import TestClient
from testcontainers.postgres import PostgresContainer
from testcontainers.redis import RedisContainer


@pytest.fixture(scope="session")
def stack():
    with PostgresContainer("postgres:16-alpine") as pg, RedisContainer(
        "redis:7-alpine"
    ) as rd:
        dsn = pg.get_connection_url().replace("postgresql+psycopg2", "postgresql")
        url = f"redis://{rd.get_container_host_ip()}:{rd.get_exposed_port(6379)}/0"
        yield dsn, url


@pytest.fixture
def client(stack, monkeypatch):
    dsn, redis_url = stack
    monkeypatch.setenv("DATABASE_URL", dsn)
    monkeypatch.setenv("REDIS_URL", redis_url)
    import src.main as m

    importlib.reload(m)
    with TestClient(m.app) as c:
        yield c, m


def test_create_and_list_round_trip(client):
    c, _ = client
    created = c.post("/tasks", json={"title": "integration"}).json()
    listed = c.get("/tasks").json()
    assert any(t["id"] == created["id"] for t in listed)


def test_completion_is_enqueued(client):
    c, m = client
    created = c.post("/tasks", json={"title": "queue me"}).json()
    assert c.post(f"/tasks/{created['id']}/complete").status_code == 202
    assert json.loads(m.rq.lpop("tasks:complete"))["id"] == created["id"]
