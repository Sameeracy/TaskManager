from datetime import date, timedelta

import pytest

from app import create_app
from app.config import TestingConfig
from app.extensions import db
from app.models import Task


@pytest.fixture()
def app():
    """Create a fresh Flask application backed by an in-memory SQLite database."""
    application = create_app(TestingConfig)

    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture()
def client(app):
    """Provide a Flask test client for HTTP requests."""
    return app.test_client()


@pytest.fixture()
def sample_tasks(app):
    """Seed representative tasks covering all statuses and priorities."""
    today = date.today()
    tasks = [
        Task(
            title="Design database schema",
            description="Define Task model with priority and status columns.",
            priority="High",
            status="Completed",
            due_date=today - timedelta(days=2),
        ),
        Task(
            title="Build Flask routes",
            description="Implement CRUD endpoints and validation.",
            priority="High",
            status="In Progress",
            due_date=today + timedelta(days=1),
        ),
        Task(
            title="Write unit tests",
            description="Cover dashboard, CRUD, and health check.",
            priority="Medium",
            status="Pending",
            due_date=today + timedelta(days=4),
        ),
        Task(
            title="Polish README documentation",
            description="Add Docker build and run instructions.",
            priority="Low",
            status="Pending",
            due_date=today - timedelta(days=1),  # overdue
        ),
    ]
    with app.app_context():
        db.session.add_all(tasks)
        db.session.commit()
        return [task.id for task in tasks]
