"""One layout for editable checkouts and self-contained, reviewed wheel assets."""

from pathlib import Path

_PACKAGE = Path(__file__).resolve().parent
BUNDLED = _PACKAGE / "_assets"
ROOT = BUNDLED if BUNDLED.is_dir() else _PACKAGE.parents[1]
