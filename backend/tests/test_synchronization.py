from unittest.mock import Mock

import pytest
from sqlalchemy import select

from app.database import (
    Base,
    create_database_engine,
    create_session_factory
)
from app.models import Contributor, Repository, Contribution
from app.collectors.github import GitHubClient
from app.services.synchronization import SynchronizationService


@pytest.fixture
def session_factory(tmp_path):
    database_path = tmp_path / "test.db"

    engine = create_database_engine(
        f"sqlite:///{database_path.as_posix()}"
    )

    Base.metadata.create_all(engine)

    try:
        yield create_session_factory(engine)
    finally:
        engine.dispose()

@pytest.fixture
def client():
    client = Mock(spec=GitHubClient)

    client.get_user.return_value = {
        "id": 12345,
        "login": "example-user",
        "avatar_url": "https://example.com/avatar.png"
    }

    client.get_repository.return_value = {
        "id": 67890,
        "owner": {"login": "bitcoin"},
        "name": "bitcoin",
        "html_url": "https://github.com/bitcoin/bitcoin",
        "private": False
    }

    client.get_pull_requests.return_value = [
        {
            "node_id": "PR_example",
            "title": "Add test coverage",
            "html_url": "https://github.com/bitcoin/bitcoin/pull/1",
            "repository_url": (
                "https://api.github.com/repos/bitcoin/bitcoin"
            ),
            "created_at": "2026-12-01T12:00:00Z",
            "pull_request": {
                "merged_at": None
            }
        }
    ]

    return client

def test_sync_contributor(session_factory, client):
    service = SynchronizationService(client, session_factory)

    created = service.sync_contributor("example-user")

    assert created == 1

    with session_factory() as session:
        contributors = session.scalars(
            select(Contributor)
        ).all()

        repositories = session.scalars(
            select(Repository)
        ).all()

        contributions = session.scalars(
            select(Contribution)
        ).all()

        assert len(contributors) == 1
        assert len(repositories) == 1
        assert len(contributions) == 1

        contribution = contributions[0]

        assert contribution.external_id == "PR_example"
        assert contribution.type == "pull_request_opened"
        assert contribution.contributor_id == contributors[0].id
        assert contribution.repository_id == repositories[0].id

def test_sync_prevents_duplicates(session_factory, client):
    service = SynchronizationService(client, session_factory)

    assert service.sync_contributor("example-user") == 1
    assert service.sync_contributor("example-user") == 0

    with session_factory() as session:
        contributions = session.scalars(
            select(Contribution)
        ).all()

        assert len(contributions) == 1

def test_sync_detects_merged_pull_request(session_factory, client):
    service = SynchronizationService(client, session_factory)

    assert service.sync_contributor("example-user") == 1

    client.get_pull_requests.return_value[0][
        "pull_request"
    ]["merged_at"] = "2026-12-05T12:00:00Z"

    assert service.sync_contributor("example-user") == 1

    with session_factory() as session:
        contributions = session.scalars(
            select(Contribution)
        ).all()

        assert len(contributions) == 2

        types = {contribution.type for contribution in contributions}

        assert types == {
            "pull_request_opened",
            "pull_request_merged"
        }

    assert service.sync_contributor("example-user") == 0