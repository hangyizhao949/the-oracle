"""Synchronous SQLAlchemy engine and session factory."""

from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings


@lru_cache(maxsize=1)
def _session_factory() -> sessionmaker[Session]:
    """Build the configured session factory on first runtime use.

    Importing the ASGI app must remain possible for tooling and tests that do
    not need a database connection. Settings are therefore loaded only when
    FastAPI resolves the session dependency for a request.
    """
    settings = Settings()
    engine: Engine = create_engine(str(settings.database_url))
    return sessionmaker(bind=engine, class_=Session, autoflush=False, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed afterwards."""
    with _session_factory()() as session:
        yield session
