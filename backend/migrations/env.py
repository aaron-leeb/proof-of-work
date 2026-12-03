import os
from logging.config import fileConfig

from alembic import context

from app.database import (
    Base,
    DEFAULT_DB_PATH,
    create_database_engine
)
from app import models


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline():
    database_url = os.getenv("DATABASE_URL") or (f"sqlite:///{DEFAULT_DB_PATH.as_posix()}")

    context.configure(url=database_url, target_metadata=target_metadata, literal_binds=True, dialect_opts={"paramstyle": "named"})

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    engine = create_database_engine()

    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=target_metadata, render_as_batch=engine.dialect.name == "sqlite")

            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
