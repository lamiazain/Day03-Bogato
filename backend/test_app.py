"""Unit tests for the API. No real database needed — the DB layer is mocked,
so this runs fast in CI. This is the "testing" part of the lesson.
"""

from unittest.mock import MagicMock, patch

import pytest

import app as app_module


@pytest.fixture
def client():
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()


def _fake_conn(fetch_value):
    """Build a fake psycopg2 connection whose cursor returns fetch_value."""
    cursor = MagicMock()
    cursor.fetchone.return_value = fetch_value
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value = cursor
    return conn


def test_health_ok(client):
    with patch.object(app_module, "get_connection", return_value=MagicMock()):
        resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_health_degraded_when_db_down(client):
    with patch.object(
        app_module, "get_connection", side_effect=app_module.OperationalError("down")
    ):
        resp = client.get("/api/health")
    assert resp.status_code == 503
    assert resp.get_json()["database"] == "unreachable"


def test_record_visit_increments(client):
    conn = _fake_conn(fetch_value=(42,))
    with patch.object(app_module, "get_connection", return_value=conn):
        resp = client.post("/api/visits")
    assert resp.status_code == 200
    assert resp.get_json()["count"] == 42


def test_get_visits_reads_count(client):
    conn = _fake_conn(fetch_value=(7,))
    with patch.object(app_module, "get_connection", return_value=conn):
        resp = client.get("/api/visits")
    assert resp.status_code == 200
    assert resp.get_json()["count"] == 7
