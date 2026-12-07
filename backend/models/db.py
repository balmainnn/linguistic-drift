"""SQLite persistence via SQLAlchemy for analyses and experiment runs."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import DateTime, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from backend.config import get_settings


class Base(DeclarativeBase):
    pass


class AnalysisRecord(Base):
    """Persisted single-text forensic analysis."""

    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    label: Mapped[str | None] = mapped_column(String(120), nullable=True)
    word_count: Mapped[int] = mapped_column(Integer, nullable=False)
    mtld: Mapped[float | None] = mapped_column(nullable=True)
    burstiness: Mapped[float] = mapped_column(nullable=False)
    pos_entropy: Mapped[float] = mapped_column(nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)


class ExperimentRunRecord(Base):
    """Persisted experiment summary metadata."""

    __tablename__ = "experiment_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    random_seed: Mapped[int] = mapped_column(Integer, nullable=False)
    total_samples: Mapped[int] = mapped_column(Integer, nullable=False)
    summary_json: Mapped[str] = mapped_column(Text, nullable=False)


def get_engine():
    settings = get_settings()
    db_path = Path(settings.database_url.replace("sqlite:///", ""))
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(settings.database_url, connect_args={"check_same_thread": False})


_ENGINE = None
_SessionLocal = None


def init_db() -> None:
    global _ENGINE, _SessionLocal
    if _ENGINE is None:
        _ENGINE = get_engine()
        _SessionLocal = sessionmaker(bind=_ENGINE, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=_ENGINE)


def get_db_session() -> Session:
    if _SessionLocal is None:
        init_db()
    assert _SessionLocal is not None
    return _SessionLocal()


def save_analysis_record(
    label: str | None,
    word_count: int,
    mtld: float | None,
    burstiness: float,
    pos_entropy: float,
    payload: dict[str, Any],
) -> int:
    """Persist an analysis result to SQLite and return its ID."""
    with get_db_session() as session:
        rec = AnalysisRecord(
            label=label,
            word_count=word_count,
            mtld=mtld,
            burstiness=burstiness,
            pos_entropy=pos_entropy,
            payload_json=json.dumps(payload),
        )
        session.add(rec)
        session.commit()
        session.refresh(rec)
        return rec.id


def save_experiment_run(random_seed: int, total_samples: int, summary: dict[str, Any]) -> int:
    """Persist an experiment run summary to SQLite."""
    with get_db_session() as session:
        rec = ExperimentRunRecord(
            random_seed=random_seed,
            total_samples=total_samples,
            summary_json=json.dumps(summary),
        )
        session.add(rec)
        session.commit()
        session.refresh(rec)
        return rec.id
