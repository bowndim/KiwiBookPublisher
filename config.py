# config.py  –  credentials and path settings
#
# Values are read from environment variables first, then fall back to the
# defaults below.  For local use, override in config_local.py (gitignored).
# For GitHub Actions, set each value as a repository secret.

import os
from pathlib import Path

# ── Gmail IMAP ────────────────────────────────────────────────────────────────
GMAIL_ADDRESS     = os.environ.get("GMAIL_ADDRESS",     "KiwiBookPublisher@gmail.com")
GMAIL_APP_PASSWORD= os.environ.get("GMAIL_APP_PASSWORD","xxxx xxxx xxxx xxxx")

# ── Inbound filter ────────────────────────────────────────────────────────────
ALLOWED_SENDER    = os.environ.get("ALLOWED_SENDER",    "FromBrotherDevice@brother.com")
EXPECTED_SUBJECT  = "From_BrotherDevice"

# ── Anthropic API ─────────────────────────────────────────────────────────────
# SDK reads ANTHROPIC_API_KEY from environment automatically — nothing needed here

# ── WordPress ─────────────────────────────────────────────────────────────────
WP_URL            = os.environ.get("WP_URL",            "https://kiwibookworld.com")
WP_USER           = os.environ.get("WP_USER",           "your-wordpress-username")
WP_APP_PASSWORD   = os.environ.get("WP_APP_PASSWORD",   "xxxx xxxx xxxx xxxx xxxx xxxx")
WP_BOOKS_PARENT   = int(os.environ.get("WP_BOOKS_PARENT", "168"))

# ── Local paths ───────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent
ROTATOR_DIR = BASE_DIR / "rotator"
