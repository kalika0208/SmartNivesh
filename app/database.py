"""Database connection (SQLAlchemy). Works with SQLite locally and Postgres in production."""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

# pool_pre_ping re-checks a connection before using it, so a hosted DB that
# went to sleep (e.g. Neon scale-to-zero) does not crash the first request.
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    """FastAPI dependency: one DB session per request, always closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables if they do not exist yet."""
    from app import models  # noqa: F401  (importing registers the tables)

    Base.metadata.create_all(bind=engine)
