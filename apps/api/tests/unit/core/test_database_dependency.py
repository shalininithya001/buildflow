from unittest.mock import MagicMock, call

import pytest

from buildflow.dependencies import database


@pytest.fixture
def mock_db(monkeypatch):
    session = MagicMock()
    session_local = MagicMock(return_value=session)

    monkeypatch.setattr(database, "SessionLocal", session_local)

    return session, session_local


def test_get_db_creates_and_yields_session(mock_db):
    session, session_local = mock_db

    generator = database.get_db()
    yielded_session = next(generator)

    assert yielded_session is session
    session_local.assert_called_once()

    generator.close()

    session.rollback.assert_not_called()
    session.close.assert_called_once()


def test_get_db_rolls_back_on_exception(mock_db):
    session, session_local = mock_db

    generator = database.get_db()
    yielded_session = next(generator)

    assert yielded_session is session

    with pytest.raises(RuntimeError, match="Database operation failed"):
        generator.throw(RuntimeError("Database operation failed"))

    session_local.assert_called_once()
    session.rollback.assert_called_once()
    session.close.assert_called_once()


def test_get_db_closes_session_after_exception(mock_db):
    session, _ = mock_db

    generator = database.get_db()
    next(generator)

    session.attach_mock(MagicMock(), "rollback_marker")

    with pytest.raises(ValueError):
        generator.throw(ValueError("Test error"))

    assert session.method_calls == [
        call.rollback(),
        call.close(),
    ]
