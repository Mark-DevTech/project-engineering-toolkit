#!/usr/bin/env python3
"""Compatibility entry point; implementation lives in toolkit scripts/."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[3] / "scripts" / "query_process_index.py"), run_name="__main__")
