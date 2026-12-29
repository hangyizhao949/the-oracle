from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_session
import app.api.routes.traditions as routes


def test_tradition_routes_are_registered_and_validate_pagination(monkeypatch) -> None:
    client = TestClient(app)

    assert client.get("/api/v1/traditions?page=0").status_code == 422
    monkeypatch.setattr(routes, "get_tradition", lambda *args, **kwargs: None)
    app.dependency_overrides[get_session] = lambda: object()
    try:
        assert client.get("/api/v1/traditions/not-a-real-id").status_code == 404
    finally:
        app.dependency_overrides.clear()
