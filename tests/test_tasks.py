from datetime import date

from app.extensions import db
from app.models import Task


def test_create_task_valid(client, app):
    """Creating a task with valid inputs persists it and redirects to detail view."""
    due = date(2027, 1, 15)
    response = client.post(
        "/tasks/new",
        data={
            "title": "Containerize Flask app",
            "description": "Write a production Dockerfile using Gunicorn.",
            "priority": "High",
            "status": "In Progress",
            "due_date": due.isoformat(),
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Containerize Flask app" in html
    assert "created successfully" in html

    with app.app_context():
        task = db.session.query(Task).filter_by(title="Containerize Flask app").first()
        assert task is not None
        assert task.priority == "High"
        assert task.status == "In Progress"
        assert task.due_date == due


def test_create_task_form_page_loads(client):
    """GET /tasks/new renders the task creation form."""
    response = client.get("/tasks/new")
    assert response.status_code == 200
    assert "Create New Task" in response.get_data(as_text=True)


def test_create_task_invalid_submissions(client, app):
    """Invalid task form inputs return HTTP 400 with field errors and do not persist."""
    cases = [
        {"title": "", "priority": "Medium", "status": "Pending"},
        {"title": "ab", "priority": "Medium", "status": "Pending"},
        {"title": "Valid Title", "priority": "Urgent", "status": "Pending"},
        {"title": "Valid Title", "priority": "Low", "status": "Archived"},
        {"title": "Valid Title", "priority": "Low", "status": "Pending", "due_date": "not-a-date"},
    ]

    for payload in cases:
        response = client.post("/tasks/new", data=payload)
        assert response.status_code == 400
        assert "Please fix the highlighted errors" in response.get_data(as_text=True)

    with app.app_context():
        assert db.session.query(Task).count() == 0


def test_view_task_detail_and_not_found(client, sample_tasks):
    """Individual task detail page renders and unknown IDs return 404."""
    task_id = sample_tasks[0]
    response = client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Design database schema" in html
    assert f"TASK #{task_id}" in html

    missing = client.get("/tasks/999999")
    assert missing.status_code == 404


def test_edit_task_valid_and_invalid(client, app, sample_tasks):
    """Editing a task updates persisted values; invalid edits return 400."""
    task_id = sample_tasks[2]

    get_resp = client.get(f"/tasks/{task_id}/edit")
    assert get_resp.status_code == 200
    assert "Write unit tests" in get_resp.get_data(as_text=True)

    bad_resp = client.post(
        f"/tasks/{task_id}/edit",
        data={"title": "x", "priority": "High", "status": "Completed"},
    )
    assert bad_resp.status_code == 400

    good_resp = client.post(
        f"/tasks/{task_id}/edit",
        data={
            "title": "Expand Pytest suite",
            "description": "Add edge-case validation tests.",
            "priority": "High",
            "status": "In Progress",
            "due_date": "2027-02-01",
        },
        follow_redirects=True,
    )
    assert good_resp.status_code == 200
    assert "updated successfully" in good_resp.get_data(as_text=True)

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.title == "Expand Pytest suite"
        assert task.priority == "High"
        assert task.status == "In Progress"
        assert task.due_date == date(2027, 2, 1)


def test_update_task_status_valid_and_invalid(client, app, sample_tasks):
    """Status update endpoint updates status and rejects invalid status values."""
    task_id = sample_tasks[2]

    response = client.post(
        f"/tasks/{task_id}/status",
        data={"status": "Completed", "next": "/tasks/"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "updated to Completed" in response.get_data(as_text=True)

    with app.app_context():
        assert db.session.get(Task, task_id).status == "Completed"

    invalid = client.post(
        f"/tasks/{task_id}/status",
        data={"status": "UnknownStatus"},
        follow_redirects=True,
    )
    assert invalid.status_code == 200
    assert "Invalid status" in invalid.get_data(as_text=True)

    with app.app_context():
        assert db.session.get(Task, task_id).status == "Completed"


def test_delete_task(client, app, sample_tasks):
    """Deleting a task removes it from the database and redirects to task list."""
    task_id = sample_tasks[0]

    response = client.post(f"/tasks/{task_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert "deleted." in response.get_data(as_text=True)

    with app.app_context():
        assert db.session.get(Task, task_id) is None


def test_filter_search_and_sort_tasks(client, sample_tasks):
    """Task list supports status filter, priority filter, title search, and sorting."""
    by_status = client.get("/tasks/?status=Completed").get_data(as_text=True)
    assert "Design database schema" in by_status
    assert "Build Flask routes" not in by_status

    by_priority = client.get("/tasks/?priority=Low").get_data(as_text=True)
    assert "Polish README documentation" in by_priority
    assert "Design database schema" not in by_priority

    by_search = client.get("/tasks/?q=Flask").get_data(as_text=True)
    assert "Build Flask routes" in by_search
    assert "Write unit tests" not in by_search

    sorted_high = client.get("/tasks/?sort=priority_desc").get_data(as_text=True)
    assert sorted_high.index("Build Flask routes") < sorted_high.index("Polish README documentation")

    sorted_low = client.get("/tasks/?sort=priority_asc").get_data(as_text=True)
    assert sorted_low.index("Polish README documentation") < sorted_low.index("Build Flask routes")
