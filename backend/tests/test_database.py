from sqlalchemy import text

from app.database import create_database_engine


def test_database_connection(tmp_path):
    database_path = tmp_path / "test.db"
    engine = create_database_engine(f"sqlite:///{database_path.as_posix()}"
    )

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))

            assert result.scalar() == 1
    finally:
        engine.dispose()


def test_sqlite_configuration(tmp_path):
    database_path = tmp_path / "test.db"
    engine = create_database_engine(f"sqlite:///{database_path.as_posix()}")

    try:
        with engine.connect() as connection:
            assert connection.exec_driver_sql("PRAGMA journal_mode").scalar() == "wal"
            assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
            assert connection.exec_driver_sql("PRAGMA busy_timeout").scalar() == 5000
    finally:
        engine.dispose()