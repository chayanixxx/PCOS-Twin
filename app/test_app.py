import pytest
from pathlib import Path


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Configure a separate database for testing
    test_database = tmp_path / "test_pcos_twin.db"

    monkeypatch.setenv(
        "SECRET_KEY",
        "testing-secret-key-not-for-production"
    )
    monkeypatch.setenv(
        "DATABASE_URL",
        f"sqlite:///{test_database.as_posix()}"
    )

    from app import create_app

    application = create_app()
    application.config.update(TESTING=True)

    yield application

    from app.extensions import db

    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_application_creation(app):
    """Check whether the Flask application is created."""
    assert app is not None
    assert app.config["TESTING"] is True


def test_home_page(client):
    """Check whether the home page responds."""
    response = client.get("/")
    assert response.status_code in (200, 302)