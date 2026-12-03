from app.main import create_app


def test_health_endpoint():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        response = client.get("/api/health")

        assert response.status_code == 200
        assert response.get_json() == {"status": "healthy"}