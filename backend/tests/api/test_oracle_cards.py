import os
import subprocess
import sys

from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_session
import app.api.routes.oracle_cards as routes


def test_oracle_card_listing_validates_status_and_hides_missing_cards() -> None:
    client = TestClient(app)

    assert client.get("/api/v1/oracle-cards?page=0").status_code == 422
    assert client.get("/api/v1/oracle-cards?status=invalid").status_code == 422


def test_oracle_card_detail_returns_404_for_missing_card(monkeypatch) -> None:
    client = TestClient(app)
    monkeypatch.setattr(routes, "get_oracle_card", lambda *args, **kwargs: None)
    app.dependency_overrides[get_session] = lambda: object()
    try:
        assert client.get("/api/v1/oracle-cards/missing-card").status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_app_import_does_not_require_database_url() -> None:
    env = os.environ.copy()
    env.pop("DATABASE_URL", None)
    env.pop("TEST_DATABASE_URL", None)
    result = subprocess.run(
        [sys.executable, "-c", "import app.main"],
        cwd=os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
