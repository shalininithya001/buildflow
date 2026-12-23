from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from api.core.config import settings

# Database engine
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=False,
)


# Database session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


# Base class for all database models
class Base(DeclarativeBase):
    pass
