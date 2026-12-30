from unittest.mock import patch

from sqlalchemy.exc import OperationalError


def test_app_startup(app):
    """Application factory creates a configured Flask app in testing mode."""
    assert app is not None
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"


def test_health_endpoint_ok(client):
    """GET /health returns HTTP 200 with healthy JSON payload."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.is_json

    data = response.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "TaskFlow"
    assert data["database"] == "ok"
    assert "version" in data
    assert "timestamp" in data


def test_health_endpoint_db_failure(client):
    """GET /health returns HTTP 503 if the database check fails."""
    with patch("app.routes.main.db.session.execute", side_effect=OperationalError("SELECT 1", {}, Exception("down"))):
        response = client.get("/health")

    assert response.status_code == 503
    data = response.get_json()
    assert data["status"] == "degraded"
    assert data["database"] == "error"


def test_404_error_page(client):
    """Unknown routes render the custom 404 page."""
    response = client.get("/non-existent-page")
    assert response.status_code == 404
    assert b"404" in response.data
    assert b"TaskFlow" in response.data
