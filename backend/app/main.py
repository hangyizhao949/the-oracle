"""ASGI application entrypoint."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import oracle_cards, readings, symbols, traditions, talisman

app = FastAPI(title="The Oracle")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)
app.include_router(traditions.router, prefix="/api/v1")
app.include_router(symbols.router, prefix="/api/v1")
app.include_router(oracle_cards.router, prefix="/api/v1")
app.include_router(readings.router, prefix="/api/v1")
app.include_router(talisman.router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    """Return a dependency-free service health response."""
    return {"status": "ok"}
