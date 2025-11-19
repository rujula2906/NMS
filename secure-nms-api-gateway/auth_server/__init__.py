"""Compatibility package for importing the legacy `auth-server` module tree.

The project structure stores the FastAPI auth service inside the
`auth-server/` directory (with a hyphen), which is not a valid Python package
name.  Tests and other Python code, however, import the service via the
underscore name `auth_server`.  This shim exposes the existing source tree as a
regular Python package by extending the package search path so that
`auth_server.*` imports resolve to the files located in `auth-server/`.
"""

from pathlib import Path
from pkgutil import extend_path

__path__ = extend_path(__path__, __name__)  # type: ignore[name-defined]

_LEGACY_DIR = Path(__file__).resolve().parent.parent / "auth-server"

if _LEGACY_DIR.exists():
    path_str = str(_LEGACY_DIR)
    if path_str not in __path__:  # type: ignore[operator]
        __path__.append(path_str)  # type: ignore[operator]
else:
    raise ModuleNotFoundError(
        "Cannot locate the legacy 'auth-server' directory required for the "
        "'auth_server' compatibility package."
    )

