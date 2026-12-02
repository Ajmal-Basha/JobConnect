from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM models.

    All JobConnect database models will inherit from this class.
    """

    pass