from datetime import date, datetime, timezone

from flask import Blueprint, current_app, jsonify, render_template
from sqlalchemy import func, select, text

from app.extensions import db
from app.models import Task

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def dashboard():
    """Render the main TaskFlow dashboard with dynamic database statistics."""
    status_counts_rows = db.session.execute(
        select(Task.status, func.count(Task.id)).group_by(Task.status)
    ).all()
    status_counts = {status: count for status, count in status_counts_rows}

    pending_tasks = status_counts.get("Pending", 0)
    in_progress_tasks = status_counts.get("In Progress", 0)
    completed_tasks = status_counts.get("Completed", 0)
    total_tasks = pending_tasks + in_progress_tasks + completed_tasks

    priority_counts_rows = db.session.execute(
        select(Task.priority, func.count(Task.id)).group_by(Task.priority)
    ).all()
    priority_counts = {priority: count for priority, count in priority_counts_rows}

    high_priority_count = priority_counts.get("High", 0)
    medium_priority_count = priority_counts.get("Medium", 0)
    low_priority_count = priority_counts.get("Low", 0)

    overdue_tasks = db.session.scalar(
        select(func.count(Task.id)).where(
            Task.due_date.is_not(None),
            Task.due_date < date.today(),
            Task.status != "Completed",
        )
    ) or 0

    completion_rate = round((completed_tasks / total_tasks) * 100, 1) if total_tasks > 0 else 0.0
    in_progress_rate = round((in_progress_tasks / total_tasks) * 100, 1) if total_tasks > 0 else 0.0
    pending_rate = round((pending_tasks / total_tasks) * 100, 1) if total_tasks > 0 else 0.0

    recent_tasks = db.session.scalars(
        select(Task).order_by(Task.created_at.desc(), Task.id.desc()).limit(6)
    ).all()

    upcoming_tasks = db.session.scalars(
        select(Task)
        .where(Task.due_date.is_not(None), Task.status != "Completed")
        .order_by(Task.due_date.asc(), Task.id.asc())
        .limit(5)
    ).all()

    stats = {
        "total": total_tasks,
        "pending": pending_tasks,
        "in_progress": in_progress_tasks,
        "completed": completed_tasks,
        "overdue": overdue_tasks,
        "completion_rate": completion_rate,
        "in_progress_rate": in_progress_rate,
        "pending_rate": pending_rate,
        "high_priority": high_priority_count,
        "medium_priority": medium_priority_count,
        "low_priority": low_priority_count,
        "high_pct": round((high_priority_count / total_tasks) * 100, 1) if total_tasks else 0.0,
        "medium_pct": round((medium_priority_count / total_tasks) * 100, 1) if total_tasks else 0.0,
        "low_pct": round((low_priority_count / total_tasks) * 100, 1) if total_tasks else 0.0,
    }

    return render_template(
        "dashboard.html",
        stats=stats,
        recent_tasks=recent_tasks,
        upcoming_tasks=upcoming_tasks,
    )


@main_bp.route("/health")
def health_check():
    """Health-check endpoint for containers, CI/CD pipelines, and load balancers."""
    db_status = "ok"
    http_status = 200

    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        current_app.logger.exception("Database health check failed")
        db_status = "error"
        http_status = 503

    payload = {
        "status": "ok" if http_status == 200 else "degraded",
        "service": current_app.config.get("APP_NAME", "TaskFlow"),
        "version": current_app.config.get("APP_VERSION", "1.0.0"),
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    return jsonify(payload), http_status
