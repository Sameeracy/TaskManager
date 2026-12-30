from datetime import date
from app.models import PRIORITY_CHOICES, STATUS_CHOICES

MAX_TITLE_LENGTH = 150
MAX_DESCRIPTION_LENGTH = 2000


def validate_task_form(form_data: dict) -> tuple[dict, dict]:
    """Validate task create/edit form data.

    Returns (cleaned_data, errors) where errors maps field names to error messages.
    """
    errors: dict[str, str] = {}

    title = (form_data.get("title") or "").strip()
    description = (form_data.get("description") or "").strip()
    priority = (form_data.get("priority") or "").strip()
    status = (form_data.get("status") or "Pending").strip()
    due_date_raw = (form_data.get("due_date") or "").strip()

    if not title:
        errors["title"] = "Task title is required."
    elif len(title) < 3:
        errors["title"] = "Task title must be at least 3 characters long."
    elif len(title) > MAX_TITLE_LENGTH:
        errors["title"] = f"Task title must not exceed {MAX_TITLE_LENGTH} characters."

    if len(description) > MAX_DESCRIPTION_LENGTH:
        errors["description"] = (
            f"Description must not exceed {MAX_DESCRIPTION_LENGTH} characters."
        )

    if priority not in PRIORITY_CHOICES:
        errors["priority"] = f"Priority must be one of: {', '.join(PRIORITY_CHOICES)}."

    if status not in STATUS_CHOICES:
        errors["status"] = f"Status must be one of: {', '.join(STATUS_CHOICES)}."

    due_date_parsed = None
    if due_date_raw:
        try:
            due_date_parsed = date.fromisoformat(due_date_raw)
        except ValueError:
            errors["due_date"] = "Due date must be a valid date (YYYY-MM-DD)."

    cleaned = {
        "title": title,
        "description": description,
        "priority": priority,
        "status": status,
        "due_date": due_date_parsed,
    }
    return cleaned, errors


def validate_status(status_value: str | None) -> tuple[str | None, str | None]:
    """Validate a single task status value."""
    status = (status_value or "").strip()
    if status not in STATUS_CHOICES:
        return None, f"Invalid status. Choose from: {', '.join(STATUS_CHOICES)}."
    return status, None
