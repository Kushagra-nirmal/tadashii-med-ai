# Tadashii Med AI

[![CI](https://github.com/Kushagra-nirmal/tadashii-med-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/Kushagra-nirmal/tadashii-med-ai/actions/workflows/ci.yml)

A local health-journal prototype built with Flask and SQLite. It is a
learning project for organising personal health notes on your own computer —
not a medical product.

> **Demo disclaimer:** All data in this project is fictional demo data. The
> app does not diagnose illness, recommend or prescribe medication, calculate
> dosages, or monitor medical emergencies. The Care Directory listings are
> invented placeholders, not real doctors, hospitals, or pharmacies. In a
> real emergency, call your local emergency number immediately.

## Features

- **Health Journal (`/`)** — create, view, edit, and delete journal entries
  (date, title, self-reported symptoms, notes) with server-side validation
  (date format, title ≤ 100 characters, symptoms ≤ 500, notes ≤ 5,000).
- **Doctor Summary (`/summary`)** — date-range filtered, printable view of
  entries to support a conversation with a clinician. Every note is labelled
  as self-reported and non-clinical.
- **Care Directory (`/directory`)** — fictional doctors, hospitals, and
  pharmacies with category tabs and keyword search (name, role, facility,
  address, languages, accessibility, services).
- **CSRF protection** — every form carries a per-session token; POST requests
  without a valid token are rejected with HTTP 400.
- **Local-only storage** — entries live in a local SQLite file
  (`instance/tadashii_demo.db`). No accounts, no telemetry, no cloud sync.
- **Demo disclaimers on every screen**, plus friendly 400/404 error pages.

## Tech stack

- Python 3.11+
- Flask >= 3.1, < 4.0 (only runtime dependency)
- SQLite (Python standard library)
- Jinja2 templates + plain CSS (no JavaScript framework)
- pytest for tests (development only)

## Project structure

```text
tadashii-med-ai/
├── app.py                  # Entry point: python app.py -> http://127.0.0.1:5000
├── tadashii/
│   ├── __init__.py         # App factory, config, CSRF hook, template filter, error handlers
│   ├── db.py               # SQLite helpers (get_db, db_session, initialize_database)
│   ├── data.py             # Fictional Care Directory sample data
│   └── routes.py           # Journal / summary / directory routes + form validation
├── templates/              # Jinja2 templates (base, index, summary, directory, edit, error)
├── static/style.css
├── tests/test_app.py       # pytest + Flask test client (temporary database)
├── requirements.txt        # Runtime dependency (Flask)
├── requirements-dev.txt    # Test dependency (pytest)
└── LICENSE                 # MIT
```

## Setup and run

### Windows (PowerShell)

```powershell
cd tadashii-med-ai
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If script execution is restricted, run the venv Python directly instead of
activating: `.\.venv\Scripts\python.exe app.py`.

### macOS / Linux

```bash
cd tadashii-med-ai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000> in your browser. The server binds to
`127.0.0.1` only, so it is not reachable from other devices. Press `Ctrl+C`
to stop it. The SQLite database is created automatically at
`instance/tadashii_demo.db` on first run.

Optionally set `TADASHII_SESSION_KEY` in the environment to use a fixed
session key; otherwise a fresh random key is generated on each run (fine for
this local prototype).

## Running the tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

The tests use Flask's test client with a temporary database, so your real
`instance/tadashii_demo.db` is never touched. They cover: index page load,
entry creation with CSRF token, invalid date/title rejection, POST without
CSRF returning 400, summary page and date filtering, directory page and
category filter, edit/delete, and the 404 page.

## Screenshots

## Screenshots

| Health Journal | Doctor Summary | Care Directory |
|---|---|---|
| ![Health Journal](docs/screenshots/journal.png) | ![Doctor Summary](docs/screenshots/summary.png) | ![Care Directory](docs/screenshots/directory.png) |

_Real screenshots of the app running locally with fictional demo data._

Screenshots will be added here. For now, run the app locally to see the
three screens: Health Journal, Doctor Summary, and Care Directory.

## Safety and design principles

- **Patient ownership:** the person controls their notes and chooses what to
  print or discuss.
- **Source and date clarity:** every summary note states its date and source
  ("User-entered journal note").
- **Strictly local:** no network telemetry, cloud synchronisation, or remote
  servers.
- **No diagnostic or prescription claims**, and no simulated vitals without
  real hardware sensors.
- **Clear demo disclaimers** on every screen.

## Limitations

This is an educational prototype: no user accounts or authentication, no
encryption at rest, and no clinical validation. Always use fictional
information. In any real-life medical emergency, call your local emergency
number immediately.

## License

MIT — see [LICENSE](LICENSE).
