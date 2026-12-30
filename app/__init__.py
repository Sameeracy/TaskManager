import logging
from pathlib import Path

from flask import Flask, render_template
from sqlalchemy import event

from app.config import get_config_class
from app.extensions import db
from app.models import PRIORITY_CHOICES, STATUS_CHOICES


def _ensure_sqlite_directory(database_uri: str) -> None:
    """Create parent directory for file-based SQLite databases if missing."""
    if not database_uri.startswith("sqlite:///"):
        return
    raw_path = database_uri.removeprefix("sqlite:///")
    if not raw_path or raw_path == ":memory:":
        return
    db_path = Path(raw_path)
    if db_path.parent:
        db_path.parent.mkdir(parents=True, exist_ok=True)


def _configure_sqlite_pragmas(app: Flask) -> None:
    """Apply safe concurrency pragmas for SQLite connections."""
    uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if not uri.startswith("sqlite:"):
        return

    is_memory = ":memory:" in uri

    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA busy_timeout=5000")
            if not is_memory:
                cursor.execute("PRAGMA journal_mode=WAL")
        except Exception:
            # Skip silently for non-SQLite drivers or restricted environments.
            pass
        finally:
            cursor.close()

    with app.app_context():
        event.listen(db.engine, "connect", _set_sqlite_pragma)


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(404)
    def not_found_error(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        app.logger.exception("Unhandled internal server error")
        return render_template("errors/500.html"), 500


def _register_security_headers(app: Flask) -> None:
    @app.after_request
    def apply_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response


def _register_template_context(app: Flask) -> None:
    @app.context_processor
    def inject_globals():
        return {
            "app_name": app.config.get("APP_NAME", "TaskFlow"),
            "app_version": app.config.get("APP_VERSION", "1.0.0"),
            "priority_choices": PRIORITY_CHOICES,
            "status_choices": STATUS_CHOICES,
        }


def create_app(config_object=None) -> Flask:
    """Application factory for creating and configuring the TaskFlow Flask app."""
    app = Flask(__name__)

    if config_object is None:
        config_class = get_config_class()
        app.config.from_object(config_class)
    elif isinstance(config_object, str):
        app.config.from_object(get_config_class(config_object))
    else:
        app.config.from_object(config_object)

    if not app.testing and not app.debug and not app.config.get("SECRET_KEY_FROM_ENV", False):
        app.logger.warning(
            "SECRET_KEY environment variable is not set; using an ephemeral key. "
            "Set SECRET_KEY in production for persistent sessions."
        )

    if not app.testing:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        )

    _ensure_sqlite_directory(app.config["SQLALCHEMY_DATABASE_URI"])
    db.init_app(app)
    _configure_sqlite_pragmas(app)

    from app.routes.main import main_bp
    from app.routes.tasks import tasks_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(tasks_bp)

    _register_error_handlers(app)
    _register_security_headers(app)
    _register_template_context(app)

    with app.app_context():
        db.create_all()

    return app
