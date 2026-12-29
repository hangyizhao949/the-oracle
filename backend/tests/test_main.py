from fastapi import FastAPI

from app.main import app


def test_application_is_instantiated() -> None:
    assert isinstance(app, FastAPI)
