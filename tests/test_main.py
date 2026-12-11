from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Order, User


@pytest.fixture
def test_db() -> Generator[sessionmaker[Session], None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker[Session](
        bind=engine, autoflush=False, autocommit=False
    )

    yield test_session
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def client(test_db: sessionmaker[Session]) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        db = test_db()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def test_read_root(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Hello, world!"}


def test_register_user_persists_user_and_schedules_email(
    client: TestClient,
    test_db: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent_emails: list[tuple[str, str]] = []
    monkeypatch.setattr(
        "app.main.send_welcome_email",
        lambda email, name: sent_emails.append((email, name)),
    )

    response = client.post(
        "/register",
        json={"name": "Ada Lovelace", "email": "ada@example.com"},
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Ada Lovelace",
        "email": "ada@example.com",
    }
    assert sent_emails == [("ada@example.com", "Ada Lovelace")]
    with test_db() as db:
        saved_user = db.query(User).filter_by(email="ada@example.com").one()
        assert saved_user.name == "Ada Lovelace"


def test_register_user_rejects_invalid_email(client: TestClient) -> None:
    response = client.post(
        "/register",
        json={"name": "Ada Lovelace", "email": "not-an-email"},
    )

    assert response.status_code == 422


def test_order_relationship_links_order_to_user(
    test_db: sessionmaker[Session],
) -> None:
    with test_db() as db:
        user = User(name="Ada Lovelace", email="ada@example.com")
        order = Order()
        user.orders.append(order)
        db.add(user)
        db.commit()

        assert order.user_id == user.id
        assert order.user.id == user.id
        assert db.query(Order).filter_by(user_id=user.id).one() is order
