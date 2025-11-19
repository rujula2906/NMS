"""Compatibility package for importing the legacy `mock-nms` module tree.

This mirrors the approach used for `auth_server`, exposing the files located
under `mock-nms/` via an underscore-based package name to satisfy Python import
rules.
"""

from pathlib import Path
from pkgutil import extend_path

__path__ = extend_path(__path__, __name__)  # type: ignore[name-defined]

_LEGACY_DIR = Path(__file__).resolve().parent.parent / "mock-nms"

if _LEGACY_DIR.exists():
    path_str = str(_LEGACY_DIR)
    if path_str not in __path__:  # type: ignore[operator]
        __path__.append(path_str)  # type: ignore[operator]
else:
    raise ModuleNotFoundError(
        "Cannot locate the legacy 'mock-nms' directory required for the "
        "'mock_nms' compatibility package."
    )

