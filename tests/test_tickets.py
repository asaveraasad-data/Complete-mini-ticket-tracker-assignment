"""API tests using isolated SQLite files from pytest's tmp_path fixture."""
import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import create_app


def client_for(tmp_path: Path) -> TestClient:
    return TestClient(create_app(db_path=tmp_path / "isolated.db"))


def test_health_and_create_list(tmp_path):
    client = client_for(tmp_path)
    assert client.get("/health").json() == {"status": "ok"}
    created = client.post("/tickets", json={"title": "Demo task", "priority": "high"})
    assert created.status_code == 201
    assert created.json()["status"] == "open"
    items = client.get("/tickets").json()
    assert len(items) == 1 and items[0]["id"] == created.json()["id"]


def test_update_status_and_priority(tmp_path):
    client = client_for(tmp_path)
    ticket = client.post("/tickets", json={"title": "Update me"}).json()
    response = client.patch(f"/tickets/{ticket['id']}",
                            json={"status": "in_progress", "priority": "high"})
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"
    assert response.json()["priority"] == "high"


def test_invalid_priority_and_status_return_422(tmp_path):
    client = client_for(tmp_path)
    assert client.post("/tickets", json={"title": "Bad", "priority": "urgent"}).status_code == 422
    ticket = client.post("/tickets", json={"title": "Valid"}).json()
    assert client.patch(f"/tickets/{ticket['id']}", json={"status": "blocked"}).status_code == 422


def test_blank_title_returns_422(tmp_path):
    client = client_for(tmp_path)
    assert client.post("/tickets", json={"title": "   "}).status_code == 422


def test_update_missing_ticket_returns_404(tmp_path):
    client = client_for(tmp_path)
    assert client.patch("/tickets/9999", json={"status": "done"}).status_code == 404


def test_filter_and_delete_ticket(tmp_path):
    client = client_for(tmp_path)
    one = client.post("/tickets", json={"title": "High task", "priority": "high"}).json()
    client.post("/tickets", json={"title": "Low task", "priority": "low"})
    assert len(client.get("/tickets", params={"priority": "high"}).json()) == 1
    assert client.delete(f"/tickets/{one['id']}").status_code == 204
    assert client.delete(f"/tickets/{one['id']}").status_code == 404
