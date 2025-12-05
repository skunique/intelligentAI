"""
INTELLICT AI - Streamlit Frontend
Separated frontend entrypoint that uses backend configuration and services.
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import the root app.py
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

from backend.config import APP_TITLE, APP_SUBTITLE, APP_DESCRIPTION
from backend.groq_client import get_client

# Reuse the existing Streamlit UI logic from the original app
from app import main  # type: ignore  # legacy module kept as UI implementation


if __name__ == "__main__":
    main()


