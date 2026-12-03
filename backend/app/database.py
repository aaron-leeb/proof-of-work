import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "proof-of-work.db"


class Base(DeclarativeBase):
    pass


def create_database_engine(database_url=None):
    database_url = database_url or os.getenv("DATABASE_URL")

    if not database_url:
        DEFAULT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        database_url = f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"

    engine = create_engine(database_url)

    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def configure_sqlite(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()

            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA busy_timeout=5000")

            cursor.close()

        with engine.connect() as connection:
            connection.exec_driver_sql("PRAGMA journal_mode=WAL")

    return engine


def create_session_factory(engine):
    return sessionmaker(bind=engine)