import os
import requests

class GitHubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self, token=None):
        token = token or os.getenv("GITHUB_TOKEN")

        self.session = requests.Session()

        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        })

        if token:
            self.session.headers["Authorization"] = (f"Bearer {token}")

    def get_user(self, username):
        response = self.session.get(f"{self.BASE_URL}/users/{username}", timeout=30)
        response.raise_for_status()
        return response.json()

    def get_repository(self, owner, name):
        response = self.session.get(f"{self.BASE_URL}/repos/{owner}/{name}", timeout=30)
        response.raise_for_status()
        return response.json()

    def get_pull_requests(self, username):
        url = f"{self.BASE_URL}/search/issues"

        params = {
            "q": f"author:{username} is:pr is:public",
            "sort": "created",
            "order": "desc",
            "per_page": 100
        }

        pull_requests = []

        while url:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data["incomplete_results"]:
                raise RuntimeError("GitHub returned incomplete search results")

            if data["total_count"] > 1000:
                raise RuntimeError("Search exceeds GitHub's 1000 result limit")

            pull_requests.extend(data["items"])

            url = response.links.get("next", {}).get("url")
            params = None  # Only send params on the first request

        return pull_requests
            