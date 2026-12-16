from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from common.config import POSTGRES_URL


class Base(DeclarativeBase):
    pass


def _psycopg_url() -> URL:
    return make_url(POSTGRES_URL).set(drivername="postgresql+psycopg")


engine = create_engine(
    _psycopg_url(),
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def init_db() -> None:
    from common import models  # noqa: F401
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()