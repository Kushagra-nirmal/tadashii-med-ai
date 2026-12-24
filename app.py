from __future__ import annotations

import hmac
import os
import secrets
import sqlite3
import sys
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Iterator

# If .packages directory exists (bundled dependencies), ensure Python can load Flask from it
PROJECT_DIR = Path(__file__).resolve().parent
PACKAGES_DIR = PROJECT_DIR / ".packages"
if PACKAGES_DIR.is_dir() and str(PACKAGES_DIR) not in sys.path:
    sys.path.insert(0, str(PACKAGES_DIR))

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

INSTANCE_DIR = PROJECT_DIR / "instance"
DATABASE_PATH = INSTANCE_DIR / "tadashii_demo.db"

app = Flask(__name__, instance_path=str(INSTANCE_DIR), instance_relative_config=True)

# A fresh key is used for each local run unless one is provided in the environment.
# This is suitable only for this local learning prototype, not a deployed service.
app.secret_key = os.environ.get("TADASHII_SESSION_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


# Fictional sample care directory entries for demonstration and learning.
# These listings are completely fictional placeholders to test interface workflows.
SAMPLE_DIRECTORY: list[dict[str, object]] = [
    {
        "id": "doc-1",
        "category": "doctors",
        "category_label": "Doctor / Clinician",
        "badge_class": "badge-doctor",
        "name": "Dr. Maya Lin, MD (Fictional General Practice)",
        "role": "Family Medicine & General Wellness (Sample)",
        "facility": "Oakridge Community Health Group (Fictional Clinic)",
        "address": "120 Elmwood Avenue, Suite 300, Demo City, ST 00000",
        "phone": "(555) 014-2201 (Simulated demo line)",
        "hours": "Mon–Thu 9:00 AM – 4:30 PM, Fri 9:00 AM – 1:00 PM",
        "languages": "English, Spanish (Simulated)",
        "services": [
            "Routine wellness conversations",
            "General well-being reviews",
            "Patient note coordination",
        ],
        "accessibility": "Step-free ramp, automatic front doors, accessible restrooms",
        "demo_note": "Fictional profile for interface testing. Not a real doctor or practice.",
    },
    {
        "id": "doc-2",
        "category": "doctors",
        "category_label": "Doctor / Clinician",
        "badge_class": "badge-doctor",
        "name": "Dr. Ethan Brooks, DO (Fictional Internal Medicine)",
        "role": "Adult Primary Care & Health Review (Sample)",
        "facility": "River North Medical Suite (Fictional Clinic)",
        "address": "450 Harbor Point Blvd, Building B, Demo City, ST 00000",
        "phone": "(555) 018-9934 (Simulated demo line)",
        "hours": "Mon–Fri 8:00 AM – 5:00 PM",
        "languages": "English (Simulated)",
        "services": [
            "Adult health checkups",
            "Lifestyle well-being discussions",
            "Coordinated care reviews",
        ],
        "accessibility": "Elevator access to second floor, wide examination corridors",
        "demo_note": "Fictional profile for interface testing. Not a real doctor or practice.",
    },
    {
        "id": "doc-3",
        "category": "doctors",
        "category_label": "Doctor / Clinician",
        "badge_class": "badge-doctor",
        "name": "Dr. Sofia Patel, MD (Fictional Pediatrics)",
        "role": "Pediatric & Family Consultation (Sample)",
        "facility": "Sunnybrook Children's Care (Fictional Clinic)",
        "address": "782 Meadowlark Lane, Suite 102, Demo City, ST 00000",
        "phone": "(555) 019-4412 (Simulated demo line)",
        "hours": "Mon–Fri 8:30 AM – 4:00 PM",
        "languages": "English, Hindi (Simulated)",
        "services": [
            "Growth and development notes",
            "Child wellness reviews",
            "Family health education",
        ],
        "accessibility": "Stroller and wheelchair friendly, sensory-quiet waiting corner",
        "demo_note": "Fictional profile for interface testing. Not a real doctor or practice.",
    },
    {
        "id": "hosp-1",
        "category": "hospitals",
        "category_label": "Hospital / Urgent Care",
        "badge_class": "badge-hospital",
        "name": "Cedar Grove Community Hospital (Fictional)",
        "role": "General Community Facility & Outpatient Services (Sample)",
        "facility": "Cedar Grove Regional Health Network (Fictional)",
        "address": "1500 Cedar Grove Way, Demo City, ST 00000",
        "phone": "(555) 011-8000 (Simulated demo line)",
        "hours": "Main Facility: 24/7 (Simulated) · Information Desk: 8:00 AM – 6:00 PM",
        "languages": "Interpretation assistance available on request (Simulated)",
        "services": [
            "Outpatient diagnostic imaging",
            "Routine laboratory blood draw station",
            "Inpatient medical recovery wings",
        ],
        "accessibility": "Full ADA accessibility, dedicated drop-off loop, braille signage",
        "demo_note": "Fictional hospital listing. In a real emergency, call local emergency services immediately.",
    },
    {
        "id": "hosp-2",
        "category": "hospitals",
        "category_label": "Hospital / Urgent Care",
        "badge_class": "badge-hospital",
        "name": "Metro Valley Urgent Care Center (Fictional)",
        "role": "Walk-in Minor Illness & Same-Day Clinic (Sample)",
        "facility": "Metro Health Partners (Fictional)",
        "address": "320 West Market St, Suite 15, Demo City, ST 00000",
        "phone": "(555) 017-6211 (Simulated demo line)",
        "hours": "Mon–Sun 8:00 AM – 8:00 PM (Simulated)",
        "languages": "English, Spanish (Simulated)",
        "services": [
            "Same-day minor issue evaluation",
            "Basic on-site checkups",
            "Non-critical symptom consultations",
        ],
        "accessibility": "Street-level direct entrance with zero steps, power-assisted doors",
        "demo_note": "Fictional walk-in clinic. Not equipped for real-life emergencies.",
    },
    {
        "id": "pharm-1",
        "category": "pharmacies",
        "category_label": "Pharmacy",
        "badge_class": "badge-pharmacy",
        "name": "Greenfield Community Pharmacy (Fictional)",
        "role": "Neighborhood Retail & Wellness Dispensary (Sample)",
        "facility": "Greenfield Health Care Cooperative (Fictional)",
        "address": "512 Main Street, Demo City, ST 00000",
        "phone": "(555) 013-7744 (Simulated demo line)",
        "hours": "Mon–Fri 8:00 AM – 7:00 PM, Sat 9:00 AM – 3:00 PM",
        "languages": "English (Simulated)",
        "services": [
            "Medication container review",
            "Over-the-counter wellness supplies",
            "Pharmacist consultation meetings",
        ],
        "accessibility": "Street-level entrance with wide retail aisles",
        "demo_note": "Fictional pharmacy demonstration. Does not stock or dispense real medications.",
    },
    {
        "id": "pharm-2",
        "category": "pharmacies",
        "category_label": "Pharmacy",
        "badge_class": "badge-pharmacy",
        "name": "Harborview Care Chemist (Fictional)",
        "role": "Extended-Hours Community Chemist (Sample)",
        "facility": "Harborview Health Annex (Fictional)",
        "address": "890 Coastal Boulevard, Suite A, Demo City, ST 00000",
        "phone": "(555) 016-5532 (Simulated demo line)",
        "hours": "Mon–Sat 7:30 AM – 9:00 PM, Sun 10:00 AM – 5:00 PM",
        "languages": "English, Mandarin (Simulated)",
        "services": [
            "Personal health supplies",
            "First-aid and daily health accessories",
            "General wellness counseling",
        ],
        "accessibility": "Drive-through pick-up lane, automated entrance",
        "demo_note": "Fictional pharmacy demonstration. Does not dispense real prescription drugs.",
    },
]


def get_db() -> sqlite3.Connection:
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    connection = get_db()
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database() -> None:
    with db_session() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS journal_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_date TEXT NOT NULL,
                title TEXT NOT NULL,
                symptoms TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


def csrf_token() -> str:
    token = session.get("csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


@app.context_processor
def add_template_values() -> dict[str, object]:
    return {
        "csrf_token": csrf_token,
        "today": date.today().isoformat(),
    }


@app.template_filter("format_date")
def format_date_filter(value: str) -> str:
    """Format an ISO date string (YYYY-MM-DD) into a human-friendly format (e.g. Oct 28, 2026)."""
    if not value:
        return ""
    try:
        parsed = date.fromisoformat(value)
        return parsed.strftime("%b %d, %Y")
    except (ValueError, TypeError):
        return value


@app.before_request
def protect_form_submissions() -> None:
    if request.method != "POST":
        return
    submitted = request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    if not submitted or not expected or not hmac.compare_digest(submitted, expected):
        abort(400, description="This form session expired or was invalid. Please refresh the page and try again.")


def clean_form() -> tuple[str, str, str, str] | None:
    entry_date = request.form.get("entry_date", "").strip()
    title = request.form.get("title", "").strip()
    symptoms = request.form.get("symptoms", "").strip()
    notes = request.form.get("notes", "").strip()

    try:
        date.fromisoformat(entry_date)
    except ValueError:
        flash("Please enter a valid date in YYYY-MM-DD format.", "error")
        return None

    if not title or len(title) > 100:
        flash("Please add a title with no more than 100 characters.", "error")
        return None
    if len(symptoms) > 500:
        flash("Symptoms description must be under 500 characters.", "error")
        return None
    if not notes or len(notes) > 5000:
        flash("Notes are required and must be under 5,000 characters.", "error")
        return None

    return entry_date, title, symptoms, notes


@app.get("/")
def index() -> str:
    with db_session() as connection:
        entries = connection.execute(
            "SELECT * FROM journal_entries ORDER BY entry_date DESC, id DESC"
        ).fetchall()
    return render_template("index.html", entries=entries, entry_count=len(entries))


@app.get("/summary")
def summary() -> str:
    start_date = request.args.get("start", "").strip()
    end_date = request.args.get("end", "").strip()

    for label, value in (("start", start_date), ("end", end_date)):
        if value:
            try:
                date.fromisoformat(value)
            except ValueError:
                flash(f"Choose a valid {label} date.", "error")
                return redirect(url_for("summary"))

    if start_date and end_date and start_date > end_date:
        flash("The start date must be on or before the end date.", "error")
        return redirect(url_for("summary"))

    clauses: list[str] = []
    parameters: list[str] = []
    if start_date:
        clauses.append("entry_date >= ?")
        parameters.append(start_date)
    if end_date:
        clauses.append("entry_date <= ?")
        parameters.append(end_date)
    query = "SELECT * FROM journal_entries"
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY entry_date ASC, id ASC"

    with db_session() as connection:
        entries = connection.execute(query, parameters).fetchall()
    return render_template(
        "summary.html",
        entries=entries,
        start_date=start_date,
        end_date=end_date,
    )


@app.get("/directory")
def directory() -> str:
    category = request.args.get("category", "all").strip().lower()
    search = request.args.get("q", "").strip()

    valid_categories = {"all", "doctors", "hospitals", "pharmacies"}
    if category not in valid_categories:
        category = "all"

    filtered = SAMPLE_DIRECTORY
    if category != "all":
        filtered = [item for item in filtered if item["category"] == category]

    if search:
        search_lower = search.lower()
        filtered = [
            item
            for item in filtered
            if search_lower in str(item["name"]).lower()
            or search_lower in str(item["role"]).lower()
            or search_lower in str(item["facility"]).lower()
            or search_lower in str(item["address"]).lower()
            or search_lower in str(item.get("languages", "")).lower()
            or search_lower in str(item.get("accessibility", "")).lower()
            or any(search_lower in str(svc).lower() for svc in item.get("services", []))
        ]

    counts = {
        "all": len(SAMPLE_DIRECTORY),
        "doctors": sum(1 for item in SAMPLE_DIRECTORY if item["category"] == "doctors"),
        "hospitals": sum(1 for item in SAMPLE_DIRECTORY if item["category"] == "hospitals"),
        "pharmacies": sum(1 for item in SAMPLE_DIRECTORY if item["category"] == "pharmacies"),
    }

    return render_template(
        "directory.html",
        listings=filtered,
        selected_category=category,
        search_query=search,
        counts=counts,
        filtered_count=len(filtered),
        total_count=len(SAMPLE_DIRECTORY),
    )


@app.post("/entries")
def create_entry():
    values = clean_form()
    if values is None:
        return redirect(url_for("index"))
    entry_date, title, symptoms, notes = values
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with db_session() as connection:
        connection.execute(
            """INSERT INTO journal_entries
               (entry_date, title, symptoms, notes, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (entry_date, title, symptoms, notes, now, now),
        )
    flash("Journal entry saved successfully.", "success")
    return redirect(url_for("index"))


@app.get("/entries/<int:entry_id>/edit")
def edit_entry(entry_id: int) -> str:
    with db_session() as connection:
        entry = connection.execute(
            "SELECT * FROM journal_entries WHERE id = ?", (entry_id,)
        ).fetchone()
    if entry is None:
        abort(404)
    return render_template("edit.html", entry=entry)


@app.post("/entries/<int:entry_id>/edit")
def update_entry(entry_id: int):
    values = clean_form()
    if values is None:
        return redirect(url_for("edit_entry", entry_id=entry_id))
    entry_date, title, symptoms, notes = values
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with db_session() as connection:
        cursor = connection.execute(
            """UPDATE journal_entries
               SET entry_date = ?, title = ?, symptoms = ?, notes = ?, updated_at = ?
               WHERE id = ?""",
            (entry_date, title, symptoms, notes, now, entry_id),
        )
    if cursor.rowcount == 0:
        abort(404)
    flash("Journal entry updated successfully.", "success")
    return redirect(url_for("index"))


@app.post("/entries/<int:entry_id>/delete")
def delete_entry(entry_id: int):
    with db_session() as connection:
        cursor = connection.execute("DELETE FROM journal_entries WHERE id = ?", (entry_id,))
    if cursor.rowcount == 0:
        abort(404)
    flash("Journal entry deleted.", "success")
    return redirect(url_for("index"))


@app.errorhandler(400)
def bad_request(error):
    return render_template(
        "error.html",
        heading="Request Expired or Invalid",
        message=getattr(error, "description", "Please refresh the page and try again."),
    ), 400


@app.errorhandler(404)
def not_found(_error):
    return render_template(
        "error.html",
        heading="Page or Entry Not Found",
        message="The requested page or journal entry could not be found. Return to the journal to continue.",
    ), 404


initialize_database()


if __name__ == "__main__":
    # Local only: 127.0.0.1 prevents exposure to outside networks
    app.run(host="127.0.0.1", port=5000, debug=False)
