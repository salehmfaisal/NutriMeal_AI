"""Convenience entry point for NutriMeal AI.

Streamlit apps must be launched through the `streamlit` CLI so their script
re-run model works correctly, so this just forwards to that command:

    python main.py
"""

import os
import subprocess
import sys


def main():
    app_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py")
    subprocess.run([sys.executable, "-m", "streamlit", "run", app_path])


if __name__ == "__main__":
    main()
