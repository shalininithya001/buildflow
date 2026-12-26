import uuid
from collections.abc import Generator

import pytest
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from buildflow.core.config import settings
from buildflow.infrastructure.database.session import SessionLocal
from buildflow.modules.auth.models import RefreshToken
from buildflow.modules.users.models import User


@pytest.fixture
def integration_email() -> Generator:
    emails: list[str] = []

    def create_email() -> str:
        email = f"integration-test-{uuid.uuid4().hex}@example.com"
        emails.append(email)
        return email

    yield create_email

    if emails:
        if settings.DATABASE_NAME != "buildflow_test":
            pytest.fail("Refusing cleanup outside buildflow_test")

        with SessionLocal() as cleanup_session:
            user_ids = select(User.id).where(User.email.in_(emails))

            cleanup_session.execute(
                delete(RefreshToken).where(RefreshToken.user_id.in_(user_ids))
            )
            cleanup_session.execute(delete(User).where(User.email.in_(emails)))
            cleanup_session.commit()


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    if settings.DATABASE_NAME != "buildflow_test":
        pytest.fail("Integration tests require DATABASE_NAME=buildflow_test")

    with SessionLocal() as session:
        yield session
        session.rollback()
