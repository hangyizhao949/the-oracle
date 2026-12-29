from fastapi.testclient import TestClient

from app.main import app
from app.api.routes import talisman as routes
from app.schemas.talisman import TalismanRecommendation


def test_talisman_endpoint_returns_validated_recommendation(monkeypatch) -> None:
    monkeypatch.setattr(
        routes,
        "recommend_intention",
        lambda *_args, **_kwargs: TalismanRecommendation(
            recipe_id="growth-sheng-46",
            composition_ids=["steady-growth", "rising-beyond"],
            label="Growth",
            symbol="升 / Sheng",
            hexagram_number=46,
            line_structure=["broken", "broken", "broken", "solid", "solid", "broken"],
            explanation="Fixture recommendation.",
            suggested_inscription="積小以高大",
            source="mock-fallback",
            review_status="draft-unreviewed",
        ),
    )
    client = TestClient(app)

    response = client.post("/api/v1/talisman/recommend", json={"intention": "I want to grow"})

    assert response.status_code == 200
    assert response.json()["recipe_id"] == "growth-sheng-46"
    assert response.json()["source"] == "mock-fallback"
    assert response.json()["schema_version"] == "talisman-guidance-v1"
    assert response.json()["review_status"] == "draft-unreviewed"


def test_talisman_endpoint_rejects_oversized_intention() -> None:
    client = TestClient(app)

    response = client.post("/api/v1/talisman/recommend", json={"intention": "x" * 501})

    assert response.status_code == 422


def test_talisman_endpoint_allows_local_frontend_origin() -> None:
    client = TestClient(app)

    response = client.options(
        "/api/v1/talisman/recommend",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"


def test_talisman_recommendation_does_not_require_a_valid_database_url(monkeypatch) -> None:
    monkeypatch.setenv("READING_PROVIDER", "mock")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://<invalid-placeholder>")
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql+psycopg://<invalid-placeholder>")

    response = TestClient(app).post(
        "/api/v1/talisman/recommend",
        json={"intention": "I want to find peace during a difficult transition."},
    )

    assert response.status_code == 200
    assert response.json()["source"] == "mock-fallback"
