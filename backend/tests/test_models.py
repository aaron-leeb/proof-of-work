import pytest

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import (
    Base,
    create_database_engine,
    create_session_factory
)
from app.models import Contributor, Community


@pytest.fixture
def session(tmp_path):
    database_path = tmp_path / "test.db"

    engine = create_database_engine(f"sqlite:///{database_path.as_posix()}")

    Base.metadata.create_all(engine)

    session_factory = create_session_factory(engine)

    try:
        with session_factory() as session:
            yield session
    finally:
        engine.dispose()

def test_create_contributor(session):
    contributor = Contributor(github_id=12345, github_username="example-user")

    session.add(contributor)
    session.commit()

    result = session.scalar(select(Contributor).where(Contributor.github_id == 12345))

    assert result is not None
    assert result.github_username == "example-user"
    assert result.is_active is True

def test_duplicate_github_id(session):
    session.add_all([
        Contributor(github_id=12345, github_username="example-user"),
        Contributor(github_id=12345, github_username="another-user")
    ])

    with pytest.raises(IntegrityError):
        session.commit()

    session.rollback()

def test_contributor_multiple_communities(session):
    contributor = Contributor(github_id=12345, github_username="example-user")

    community_one = Community(name="Fellowship 2026")
    community_two = Community(name="Fellowship 2027")

    contributor.communities.extend([community_one, community_two])

    session.add(contributor)
    session.commit()

    assert len(contributor.communities) == 2
    assert contributor in community_one.contributors
    assert contributor in community_two.contributors

    contributors = session.scalars(
        select(Contributor)
    ).all()

    assert len(contributors) == 1