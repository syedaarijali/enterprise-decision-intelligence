from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from decision_intelligence.core.config import get_settings


def make_engine(url: str | None = None):
    target = url or get_settings().database_url
    kwargs = {"connect_args": {"check_same_thread": False}} if target.startswith("sqlite") else {}
    return create_engine(target, pool_pre_ping=True, **kwargs)


engine = make_engine()
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
