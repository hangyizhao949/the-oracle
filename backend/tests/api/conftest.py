"""Shared API-test isolation from the production database dependency."""

import pytest

from app.db.session import get_session
from app.main import app


@pytest.fixture(autouse=True)
def override_database_session():
    """Keep route validation tests independent of DATABASE_URL and PostgreSQL."""
    app.dependency_overrides[get_session] = lambda: object()
    yield
    app.dependency_overrides.pop(get_session, None)
