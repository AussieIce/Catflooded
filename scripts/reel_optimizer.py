#!/usr/bin/env python3
"""Standalone wrapper for catflooded.reel_optimizer."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from catflooded.reel_optimizer import main  # noqa: E402

if __name__ == "__main__":
    main()
