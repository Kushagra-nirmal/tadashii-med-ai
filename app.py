"""Entry point for the Tadashii Med AI local prototype.

Run with:  python app.py   ->  http://127.0.0.1:5000
"""

from __future__ import annotations

import sys
from pathlib import Path

# If .packages directory exists (bundled dependencies), ensure Python can load Flask from it
PROJECT_DIR = Path(__file__).resolve().parent
PACKAGES_DIR = PROJECT_DIR / ".packages"
if PACKAGES_DIR.is_dir() and str(PACKAGES_DIR) not in sys.path:
    sys.path.insert(0, str(PACKAGES_DIR))

from tadashii import create_app

app = create_app()

if __name__ == "__main__":
    # Local only: 127.0.0.1 prevents exposure to outside networks
    app.run(host="127.0.0.1", port=5000, debug=False)
