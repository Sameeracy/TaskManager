def test_dashboard_empty_state(client):
    """Dashboard loads cleanly with an empty database and shows zero stats."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)

    assert "Dashboard" in html
    assert "No tasks yet" in html
    assert "0.0% Done" in html


def test_dashboard_dynamic_statistics(client, sample_tasks):
    """Dashboard reflects live counts, completion rate, overdue count, and recent tasks."""
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)

    # 4 total, 2 pending, 1 in progress, 1 completed -> 25.0% completion rate, 1 overdue
    assert "25.0% Done" in html
    assert "1 overdue" in html
    assert "Design database schema" in html
    assert "Build Flask routes" in html
    assert "Write unit tests" in html
    assert "Polish README documentation" in html
