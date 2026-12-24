"""Basic tests for the Tadashii Med AI prototype.

Each test runs against a temporary SQLite database (via the ``DATABASE``
config override), so the real ``instance/tadashii_demo.db`` is never touched.
All entry data below is fictional.
"""

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tadashii import create_app  # noqa: E402


@pytest.fixture()
def client(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test_tadashii.db"),
            "SECRET_KEY": "test-only-key",
        }
    )
    with app.test_client() as test_client:
        yield test_client


def csrf_token(client) -> str:
    """Load the journal page and pull the CSRF token out of the form."""
    page = client.get("/").get_data(as_text=True)
    match = re.search(r'name="csrf_token" value="([^"]+)"', page)
    assert match, "CSRF token not found on index page"
    return match.group(1)


def create_entry(client, **overrides):
    data = {
        "csrf_token": csrf_token(client),
        "entry_date": "2026-12-20",
        "title": "Fictional checkup note",
        "symptoms": "Demo symptom text",
        "notes": "Fictional demo notes for testing only.",
    }
    data.update(overrides)
    return client.post("/entries", data=data, follow_redirects=True)


def test_index_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Health journal" in response.data


def test_create_entry_with_csrf(client):
    response = create_entry(client)
    assert response.status_code == 200
    assert b"Journal entry saved successfully." in response.data
    assert b"Fictional checkup note" in response.data


def test_invalid_date_is_rejected(client):
    response = create_entry(client, entry_date="20-12-2026")
    assert b"Please enter a valid date in YYYY-MM-DD format." in response.data
    assert b"Fictional checkup note" not in response.data


def test_empty_and_overlong_title_is_rejected(client):
    response = create_entry(client, title="")
    assert b"Please add a title with no more than 100 characters." in response.data

    response = create_entry(client, title="x" * 101)
    assert b"Please add a title with no more than 100 characters." in response.data


def test_post_without_csrf_returns_400(client):
    response = client.post(
        "/entries",
        data={
            "entry_date": "2026-12-20",
            "title": "No token",
            "symptoms": "",
            "notes": "Should be rejected.",
        },
    )
    assert response.status_code == 400


def test_summary_page_loads_and_filters_by_date(client):
    create_entry(client)
    response = client.get("/summary")
    assert response.status_code == 200
    assert b"Fictional checkup note" in response.data

    # Entry is dated 2026-12-20, so a later range must exclude it.
    response = client.get("/summary?start=2027-01-01&end=2027-01-31")
    assert response.status_code == 200
    assert b"Fictional checkup note" not in response.data


def test_directory_page_and_category_filter(client):
    response = client.get("/directory")
    assert response.status_code == 200
    assert b"Dr. Maya Lin" in response.data
    assert b"Greenfield Community Pharmacy" in response.data

    response = client.get("/directory?category=pharmacies")
    assert response.status_code == 200
    assert b"Greenfield Community Pharmacy" in response.data
    assert b"Dr. Maya Lin" not in response.data


def test_edit_and_delete_entry(client):
    create_entry(client)

    edit_page = client.get("/entries/1/edit")
    assert edit_page.status_code == 200
    assert b"Fictional checkup note" in edit_page.data

    response = client.post(
        "/entries/1/edit",
        data={
            "csrf_token": csrf_token(client),
            "entry_date": "2026-12-21",
            "title": "Updated fictional note",
            "symptoms": "",
            "notes": "Updated fictional demo notes.",
        },
        follow_redirects=True,
    )
    assert b"Journal entry updated successfully." in response.data
    assert b"Updated fictional note" in response.data

    response = client.post(
        "/entries/1/delete",
        data={"csrf_token": csrf_token(client)},
        follow_redirects=True,
    )
    assert b"Journal entry deleted." in response.data
    assert b"Updated fictional note" not in response.data


def test_unknown_page_returns_404(client):
    response = client.get("/no-such-page")
    assert response.status_code == 404
    assert b"Page or Entry Not Found" in response.data
