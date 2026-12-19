from unittest.mock import Mock

from app.collectors.github import GitHubClient


def test_get_user():
    client = GitHubClient()

    response = Mock()

    response.json.return_value = {
        "id": 12345,
        "login": "example-user"
    }

    client.session.get = Mock(return_value=response)

    user = client.get_user("example-user")

    assert user["id"] == 12345
    assert user["login"] == "example-user"

    client.session.get.assert_called_once_with(
        "https://api.github.com/users/example-user",
        timeout=30
    )

def test_get_pull_requests_pagination():
    client = GitHubClient()

    first_response = Mock()
    first_response.json.return_value = {
        "total_count": 2,
        "incomplete_results": False,
        "items": [{"id": 1}]
    }

    first_response.links = {
        "next": {
            "url": "https://api.github.com/search/issues?page=2"
        }
    }

    second_response = Mock()
    second_response.json.return_value = {
        "total_count": 2,
        "incomplete_results": False,
        "items": [{"id": 2}]
    }

    second_response.links = {}

    client.session.get = Mock(
        side_effect=[first_response, second_response]
    )

    result = client.get_pull_requests("example-user")

    assert result == [{"id": 1}, {"id": 2}]
    assert client.session.get.call_count == 2