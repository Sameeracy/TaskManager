from datetime import date, datetime, timezone
from app.extensions import db

PRIORITY_CHOICES = ("Low", "Medium", "High")
STATUS_CHOICES = ("Pending", "In Progress", "Completed")

PRIORITY_RANK = {
    "High": 3,
    "Medium": 2,
    "Low": 1,
}


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Task(db.Model):
    """SQLAlchemy model representing a single TaskFlow task."""

    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True, default="")
    priority = db.Column(db.String(20), nullable=False, default="Medium", index=True)
    status = db.Column(db.String(20), nullable=False, default="Pending", index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utc_now, index=True)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=_utc_now,
        onupdate=_utc_now,
    )
    due_date = db.Column(db.Date, nullable=True, index=True)

    @property
    def is_overdue(self) -> bool:
        """Return True when the task has a past due date and is not completed."""
        if self.due_date is None or self.status == "Completed":
            return False
        return self.due_date < date.today()

    @property
    def is_due_soon(self) -> bool:
        """Return True when the task is due today or within the next 2 days."""
        if self.due_date is None or self.status == "Completed":
            return False
        delta = (self.due_date - date.today()).days
        return 0 <= delta <= 2

    def to_dict(self) -> dict:
        """Serialize task fields to a JSON-safe dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description or "",
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "is_overdue": self.is_overdue,
        }

    def __repr__(self) -> str:
        return f"<Task id={self.id} title={self.title!r} status={self.status!r}>"
