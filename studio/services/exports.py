"""
Safe exports file serving.

Provides path-safe access to files in the exports directory.
"""

from pathlib import Path
from typing import Optional

from .packs import PathTraversalError


def get_exports_dir() -> Path:
    """Get the absolute path to the exports directory."""
    studio_dir = Path(__file__).resolve().parent.parent
    repo_root = studio_dir.parent
    return repo_root / "exports"


def is_safe_export_path(path: str) -> bool:
    """
    Check if an export path is safe (no traversal attempts).

    Args:
        path: The relative path within exports/

    Returns:
        True if safe, False otherwise
    """
    if not path:
        return False

    # Block parent directory traversal
    if ".." in path:
        return False

    # Block absolute paths
    if path.startswith("/") or path.startswith("\\"):
        return False

    # Block URL-encoded variants
    if "%" in path:
        return False

    # Block null bytes
    if "\x00" in path:
        return False

    # Block backslashes (Windows path separator)
    if "\\" in path:
        return False

    return True


def safe_resolve_export(path: str) -> Path:
    """
    Safely resolve a path within the exports directory.

    Args:
        path: Relative path within exports/ (e.g., "pack_name/PACK_RENDER.html")

    Returns:
        Absolute path to the file

    Raises:
        PathTraversalError: If traversal attempt detected
        FileNotFoundError: If file doesn't exist
    """
    if not is_safe_export_path(path):
        raise PathTraversalError(f"Invalid export path: {path}")

    exports_dir = get_exports_dir()
    file_path = (exports_dir / path).resolve()

    # Verify the resolved path is under exports_dir
    try:
        file_path.relative_to(exports_dir)
    except ValueError:
        raise PathTraversalError(f"Path traversal detected: {path}")

    if not file_path.exists():
        raise FileNotFoundError(f"Export file not found: {path}")

    return file_path


def get_export_content_type(path: str) -> str:
    """
    Get the content type for an export file based on extension.

    Args:
        path: File path

    Returns:
        MIME content type string
    """
    path_lower = path.lower()

    if path_lower.endswith(".html"):
        return "text/html; charset=utf-8"
    elif path_lower.endswith(".pdf"):
        return "application/pdf"
    elif path_lower.endswith(".md"):
        return "text/markdown; charset=utf-8"
    elif path_lower.endswith(".txt"):
        return "text/plain; charset=utf-8"
    elif path_lower.endswith(".yml") or path_lower.endswith(".yaml"):
        return "text/yaml; charset=utf-8"
    elif path_lower.endswith(".json"):
        return "application/json"
    else:
        return "application/octet-stream"
