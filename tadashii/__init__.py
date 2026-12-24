"""Tadashii Med AI application factory.

Local Flask + SQLite health-journal prototype for learning. All data is
fictional demo data; this is not a medical device and does not diagnose,
prescribe, or monitor emergencies.
"""

from __future__ import annotations

import hmac
import os
import secrets
from datetime import date
from pathlib import Path

from flask import Flask, abort, render_template, request, session

from .db import DATABASE_PATH, INSTANCE_DIR, initialize_database
from .routes import register_routes

PROJECT_DIR = Path(__file__).resolve().parent.parent


def csrf_token() -> str:
    token = session.get("csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def add_template_values() -> dict[str, object]:
    return {
        "csrf_token": csrf_token,
        "today": date.today().isoformat(),
    }


def format_date_filter(value: str) -> str:
    """Format an ISO date string (YYYY-MM-DD) into a human-friendly format (e.g. Oct 28, 2026)."""
    if not value:
        return ""
    try:
        parsed = date.fromisoformat(value)
        return parsed.strftime("%b %d, %Y")
    except (ValueError, TypeError):
        return value


def protect_form_submissions() -> None:
    if request.method != "POST":
        return
    submitted = request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    if not submitted or not expected or not hmac.compare_digest(submitted, expected):
        abort(400, description="This form session expired or was invalid. Please refresh the page and try again.")


def bad_request(error):
    return render_template(
        "error.html",
        heading="Request Expired or Invalid",
        message=getattr(error, "description", "Please refresh the page and try again."),
    ), 400


def not_found(_error):
    return render_template(
        "error.html",
        heading="Page or Entry Not Found",
        message="The requested page or journal entry could not be found. Return to the journal to continue.",
    ), 404


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(
        __name__,
        instance_path=str(INSTANCE_DIR),
        instance_relative_config=True,
        template_folder=str(PROJECT_DIR / "templates"),
        static_folder=str(PROJECT_DIR / "static"),
    )

    # A fresh key is used for each local run unless one is provided in the environment.
    # This is suitable only for this local learning prototype, not a deployed service.
    app.secret_key = os.environ.get("TADASHII_SESSION_KEY") or secrets.token_hex(32)
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        DATABASE=str(DATABASE_PATH),
    )
    if test_config:
        app.config.update(test_config)

    app.context_processor(add_template_values)
    app.template_filter("format_date")(format_date_filter)
    app.before_request(protect_form_submissions)
    app.errorhandler(400)(bad_request)
    app.errorhandler(404)(not_found)

    register_routes(app)

    with app.app_context():
        initialize_database()

    return app
