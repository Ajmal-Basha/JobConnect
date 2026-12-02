
"""
JobConnect - Database Session Management

Purpose:
    Configure SQLAlchemy database connectivity.

Responsibilities:
    1. Construct the PostgreSQL connection URL.
    2. Create the SQLAlchemy engine.
    3. Configure connection pooling.
    4. Create a reusable database session factory.
"""

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


# =========================================================
# 1. DATABASE CONNECTION URL
# =========================================================

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.db_user,
    password=settings.db_password.get_secret_value(),
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name,
)


# =========================================================
# 2. SQLALCHEMY ENGINE
# =========================================================

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


# =========================================================
# 3. DATABASE SESSION FACTORY
# =========================================================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)
