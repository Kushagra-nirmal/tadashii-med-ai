"""Journal, Doctor Summary and Care Directory routes.

Routes are registered directly on the app (not a Blueprint) so endpoint
names used by the templates (``index``, ``summary``, ...) stay unchanged.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from .data import SAMPLE_DIRECTORY
from .db import db_session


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


def register_routes(app: Flask) -> None:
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
