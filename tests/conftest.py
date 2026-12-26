
import os
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url

from common.database import Base, get_db
from common.config import POSTGRES_URL
from common import models  # noqa: F401


def _test_db_url():
    test_url = os.environ.get("TEST_POSTGRES_URL")

    if not test_url:
        raise RuntimeError("TEST_POSTGRES_URL is required.")

    url = make_url(test_url).set(
        drivername="postgresql+psycopg"
    )

    if url.database != "verifier_test":
        raise RuntimeError(
            "Test database must be named verifier_test."
        )

    return url


@pytest.fixture(scope="session")
def test_engine():
    test_url = _test_db_url()
    dev_url = make_url(POSTGRES_URL)

    if test_url.database == dev_url.database:
        raise RuntimeError(
            "Test and development databases must be separate."
        )

    engine = create_engine(
        test_url,
        pool_pre_ping=True,
    )

    try:
        with engine.connect() as conn:
            database = conn.execute(
                text("SELECT current_database()")
            ).scalar()

            if database != "verifier_test":
                raise RuntimeError(
                    "Unsafe database connection."
                )

        Base.metadata.create_all(bind=engine)

        try:
            yield engine
        finally:
            Base.metadata.drop_all(bind=engine)

    finally:
        engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    session = sessionmaker(
        bind=connection,
        autocommit=False,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )()

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    from services.gateway.main import create_app

    test_app = create_app(
        db_initializer=lambda: None,
        enable_outbox_dispatcher=False,
    )

    def override_get_db():
        yield db_session

    test_app.dependency_overrides[get_db] = override_get_db

    try:
        test_ip_parts = uuid4().bytes
        test_ip = (
            f"127.{test_ip_parts[0]}.{test_ip_parts[1]}.{test_ip_parts[2]}"
        )

        with TestClient(
        test_app,
        client=(test_ip, 50000),
        ) as test_client:
            yield test_client
    finally:
        test_app.dependency_overrides.clear()
