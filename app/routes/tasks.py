from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import case, select

from app.extensions import db
from app.forms import validate_status, validate_task_form
from app.models import PRIORITY_CHOICES, PRIORITY_RANK, STATUS_CHOICES, Task

tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")

SORT_OPTIONS = (
    ("newest", "Newest First"),
    ("oldest", "Oldest First"),
    ("priority_desc", "Priority: High to Low"),
    ("priority_asc", "Priority: Low to High"),
    ("due_soon", "Due Date: Soonest"),
)


def _is_safe_local_redirect(target: str | None) -> bool:
    return bool(target) and target.startswith("/") and not target.startswith("//")


def _get_task_or_404(task_id: int) -> Task:
    task = db.session.get(Task, task_id)
    if task is None:
        abort(404)
    return task


@tasks_bp.route("/")
def list_tasks():
    """List tasks with search, status/priority filtering, and sorting."""
    status_filter = (request.args.get("status") or "").strip()
    priority_filter = (request.args.get("priority") or "").strip()
    search_query = (request.args.get("q") or "").strip()
    sort_by = (request.args.get("sort") or "newest").strip()

    stmt = select(Task)

    if status_filter in STATUS_CHOICES:
        stmt = stmt.where(Task.status == status_filter)
    else:
        status_filter = ""

    if priority_filter in PRIORITY_CHOICES:
        stmt = stmt.where(Task.priority == priority_filter)
    else:
        priority_filter = ""

    if search_query:
        escaped = search_query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        stmt = stmt.where(Task.title.ilike(f"%{escaped}%", escape="\\"))

    priority_weight = case(
        (Task.priority == "High", PRIORITY_RANK["High"]),
        (Task.priority == "Medium", PRIORITY_RANK["Medium"]),
        (Task.priority == "Low", PRIORITY_RANK["Low"]),
        else_=0,
    )

    if sort_by == "oldest":
        stmt = stmt.order_by(Task.created_at.asc(), Task.id.asc())
    elif sort_by == "priority_desc":
        stmt = stmt.order_by(priority_weight.desc(), Task.created_at.desc(), Task.id.desc())
    elif sort_by == "priority_asc":
        stmt = stmt.order_by(priority_weight.asc(), Task.created_at.desc(), Task.id.desc())
    elif sort_by == "due_soon":
        stmt = stmt.order_by(
            Task.due_date.is_(None).asc(),
            Task.due_date.asc(),
            Task.created_at.desc(),
        )
    else:
        sort_by = "newest"
        stmt = stmt.order_by(Task.created_at.desc(), Task.id.desc())

    tasks = db.session.scalars(stmt).all()

    return render_template(
        "tasks/list.html",
        tasks=tasks,
        status_filter=status_filter,
        priority_filter=priority_filter,
        search_query=search_query,
        sort_by=sort_by,
        sort_options=SORT_OPTIONS,
        has_filters=bool(status_filter or priority_filter or search_query or sort_by != "newest"),
    )


@tasks_bp.route("/new", methods=["GET", "POST"])
def create_task():
    """Create a new task with server-side validation."""
    if request.method == "POST":
        cleaned, errors = validate_task_form(request.form)
        if errors:
            flash("Please fix the highlighted errors below.", "danger")
            return (
                render_template(
                    "tasks/form.html",
                    mode="create",
                    form_values=request.form,
                    errors=errors,
                    task=None,
                ),
                400,
            )

        task = Task(
            title=cleaned["title"],
            description=cleaned["description"],
            priority=cleaned["priority"],
            status=cleaned["status"],
            due_date=cleaned["due_date"],
        )
        try:
            db.session.add(task)
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("Could not save the task due to a database error.", "danger")
            return (
                render_template(
                    "tasks/form.html",
                    mode="create",
                    form_values=request.form,
                    errors={},
                    task=None,
                ),
                500,
            )

        flash(f'Task "{task.title}" created successfully.', "success")
        return redirect(url_for("tasks.view_task", task_id=task.id))

    default_values = {"priority": "Medium", "status": "Pending"}
    return render_template(
        "tasks/form.html",
        mode="create",
        form_values=default_values,
        errors={},
        task=None,
    )


@tasks_bp.route("/<int:task_id>")
def view_task(task_id: int):
    """Display full details for a single task."""
    task = _get_task_or_404(task_id)
    return render_template("tasks/detail.html", task=task)


@tasks_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id: int):
    """Edit an existing task."""
    task = _get_task_or_404(task_id)

    if request.method == "POST":
        cleaned, errors = validate_task_form(request.form)
        if errors:
            flash("Please fix the highlighted errors below.", "danger")
            return (
                render_template(
                    "tasks/form.html",
                    mode="edit",
                    form_values=request.form,
                    errors=errors,
                    task=task,
                ),
                400,
            )

        task.title = cleaned["title"]
        task.description = cleaned["description"]
        task.priority = cleaned["priority"]
        task.status = cleaned["status"]
        task.due_date = cleaned["due_date"]

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            flash("Could not update the task due to a database error.", "danger")
            return (
                render_template(
                    "tasks/form.html",
                    mode="edit",
                    form_values=request.form,
                    errors={},
                    task=task,
                ),
                500,
            )

        flash(f'Task "{task.title}" updated successfully.', "success")
        return redirect(url_for("tasks.view_task", task_id=task.id))

    form_values = {
        "title": task.title,
        "description": task.description or "",
        "priority": task.priority,
        "status": task.status,
        "due_date": task.due_date.isoformat() if task.due_date else "",
    }
    return render_template(
        "tasks/form.html",
        mode="edit",
        form_values=form_values,
        errors={},
        task=task,
    )


@tasks_bp.route("/<int:task_id>/status", methods=["POST"])
def update_status(task_id: int):
    """Update only the status of a task."""
    task = _get_task_or_404(task_id)
    new_status, error = validate_status(request.form.get("status"))
    next_url = request.form.get("next")
    redirect_target = (
        next_url if _is_safe_local_redirect(next_url) else url_for("tasks.view_task", task_id=task.id)
    )

    if error:
        flash(error, "danger")
        return redirect(redirect_target)

    task.status = new_status
    try:
        db.session.commit()
        flash(f'Status for "{task.title}" updated to {new_status}.', "success")
    except Exception:
        db.session.rollback()
        flash("Could not update task status due to a database error.", "danger")

    return redirect(redirect_target)


@tasks_bp.route("/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id: int):
    """Delete a task permanently."""
    task = _get_task_or_404(task_id)
    title = task.title

    try:
        db.session.delete(task)
        db.session.commit()
        flash(f'Task "{title}" deleted.', "info")
    except Exception:
        db.session.rollback()
        flash("Could not delete the task due to a database error.", "danger")
        return redirect(url_for("tasks.view_task", task_id=task_id))

    return redirect(url_for("tasks.list_tasks"))
