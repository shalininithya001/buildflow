from collections.abc import Generator

from sqlalchemy.orm import Session

from buildflow.infrastructure.database.session import SessionLocal


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
