from datetime import datetime, timezone
from sqlalchemy import select
from app.models import Contributor, Repository, Contribution
from app.collectors.github import GitHubClient

class SynchronizationService:

    def __init__(self, client: GitHubClient, session_factory):
        self.client = client
        self.session_factory = session_factory

    def parse_timestamp(self, timestamp):
        return (
            datetime.fromisoformat(timestamp)
            .astimezone(timezone.utc)
            .replace(tzinfo=None)
        )

    def _get_or_create_contributor(self, session, user):
        contributor = session.scalar(
            select(Contributor)
            .where(Contributor.github_id == user["id"])
        )

        if contributor is None:
            contributor = Contributor(
                github_id=user["id"],
                github_username=user["login"],
                avatar_url=user["avatar_url"]
            )

            session.add(contributor)
        else:
            contributor.github_username = user["login"]
            contributor.avatar_url = user["avatar_url"]

        session.flush()
        return contributor

    def _get_or_create_repository(self, session, data):
        repository = session.scalar(
            select(Repository)
            .where(Repository.github_id == data["id"])
        )

        if repository is None:
            repository = Repository(
                github_id=data["id"],
                owner=data["owner"]["login"],
                name=data["name"],
                url=data["html_url"]
            )

            session.add(repository)
        else:
            repository.owner = data["owner"]["login"]
            repository.name = data["name"]
            repository.url = data["html_url"]

        session.flush()
        return repository

    def _save_contribution(self, session, contributor, repository, pr, contribution_type, timestamp):
        contribution = session.scalar(
            select(Contribution)
            .where(
                Contribution.external_id == pr["node_id"],
                Contribution.type == contribution_type
            )
        )

        if contribution is not None:
            contribution.title = pr["title"]
            contribution.url = pr["html_url"]

            return False

        contribution = Contribution(
            contributor_id=contributor.id,
            repository_id=repository.id,
            external_id=pr["node_id"],
            type=contribution_type,
            title=pr["title"],
            url=pr["html_url"],
            occurred_at=self.parse_timestamp(timestamp)
        )
        session.add(contribution)

        return True

    def sync_contributor(self, username):
        user = self.client.get_user(username)

        pull_requests = self.client.get_pull_requests(user["login"])

        repository_cache = {}

        for pr in pull_requests:
            repository_url = pr["repository_url"]

            if repository_url not in repository_cache:
                owner, name = repository_url.split("/")[-2:]

                repository_cache[repository_url] = (
                    self.client.get_repository(owner, name)
                )

        created = 0

        with self.session_factory.begin() as session:
            contributor = self._get_or_create_contributor(
                session, user
            )

            if not contributor.is_active:
                raise ValueError("Contributor is inactive")

            for pr in pull_requests:
                repository_data = repository_cache[
                    pr["repository_url"]
                ]

                if repository_data["private"]:
                    continue

                repository = self._get_or_create_repository(
                    session, repository_data
                )

                was_created = self._save_contribution(
                    session,
                    contributor,
                    repository,
                    pr,
                    "pull_request_opened",
                    pr["created_at"]
                )

                if was_created:
                    created += 1

                merged_at = pr["pull_request"]["merged_at"]

                if merged_at is not None:
                    was_created = self._save_contribution(
                        session,
                        contributor,
                        repository,
                        pr,
                        "pull_request_merged",
                        merged_at
                    )

                    if was_created:
                        created += 1

        return created