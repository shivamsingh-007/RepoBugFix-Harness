"""SQLite engine and session factory."""
from __future__ import annotations

from sqlmodel import Session, SQLModel, create_engine

from app.config import settings

engine = create_engine(settings.database_url, echo=False)


def init_db() -> None:
    """Create all tables (call once at startup)."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Session:  # type: ignore[misc]
    """Yield a DB session (FastAPI dependency)."""
    with Session(engine) as session:
        yield session  # type: ignore[misc]
