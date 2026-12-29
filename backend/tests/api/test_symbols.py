from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_session
import app.api.routes.symbols as routes


def test_symbol_routes_validate_filters_and_return_404_for_missing_ids(monkeypatch) -> None:
    client = TestClient(app)

    assert client.get("/api/v1/symbols?page_size=0").status_code == 422
    assert client.get("/api/v1/symbols?publication_status=unknown").status_code == 422
    monkeypatch.setattr(routes, "get_symbol", lambda *args, **kwargs: None)
    app.dependency_overrides[get_session] = lambda: object()
    try:
        assert client.get("/api/v1/symbols/not-a-real-id").status_code == 404
        assert client.get("/api/v1/symbols/not-a-real-id/sources").status_code == 404
        assert client.get("/api/v1/symbols/not-a-real-id/relationships").status_code == 404
    finally:
        app.dependency_overrides.clear()
