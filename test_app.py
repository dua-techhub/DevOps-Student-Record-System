import pytest
from app import create_app

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("SQLITE_PATH", str(tmp_path / "test.db"))
    return create_app().test_client()

def test_home(client):
    assert client.get("/").status_code == 200

def test_health(client):
    assert client.get("/health").json == {"status": "ok"}

def test_create(client):
    assert client.post("/students", json={"roll": "1", "name": "Demo"}).status_code == 201
    assert client.get("/students").json == [{"roll": "1", "name": "Demo"}]

def test_validation(client):
    assert client.post("/students", json={}).status_code == 400

def test_duplicate(client):
    data = {"roll": "1", "name": "Demo"}
    client.post("/students", json=data)
    assert client.post("/students", json=data).status_code == 409

def test_delete(client):
    client.post("/students", json={"roll": "1", "name": "Demo"})
    assert client.delete("/students/1").status_code == 204
    assert client.get("/students").json == []
