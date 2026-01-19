"""
Configuration management and directory structure for SliceFoundry.

Handles:
- ~/.slicefoundry/ directory structure
- Config file loading (slicefoundry.toml)
- Logging setup
"""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from .types import SliceFoundryConfig

# =============================================================================
# Directory Structure
# =============================================================================

def get_data_dir() -> Path:
    """
    Get the SliceFoundry data directory.

    Returns ~/.slicefoundry/ on Unix, %APPDATA%/slicefoundry on Windows.
    """
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home()))
    else:
        base = Path.home()

    return base / ".slicefoundry"


def get_config_path() -> Path:
    """Get path to the global config file."""
    return get_data_dir() / "config.toml"


def get_logs_dir() -> Path:
    """Get path to the logs directory."""
    return get_data_dir() / "logs"


def get_history_db_path() -> Path:
    """Get path to the history database."""
    return get_data_dir() / "history.db"


def get_cache_dir() -> Path:
    """Get path to the cache directory."""
    return get_data_dir() / "cache"


def ensure_data_dir() -> Path:
    """
    Ensure the SliceFoundry data directory exists with proper structure.

    Creates:
    - ~/.slicefoundry/
    - ~/.slicefoundry/logs/
    - ~/.slicefoundry/cache/

    Returns the data directory path.
    """
    data_dir = get_data_dir()
    data_dir.mkdir(parents=True, exist_ok=True)

    logs_dir = get_logs_dir()
    logs_dir.mkdir(exist_ok=True)

    cache_dir = get_cache_dir()
    cache_dir.mkdir(exist_ok=True)

    return data_dir


# =============================================================================
# Logging Setup
# =============================================================================

def setup_logging(verbose: bool = False) -> logging.Logger:
    """
    Set up logging for SliceFoundry.

    Logs to both stderr (for user-visible messages) and a file (for debugging).

    Args:
        verbose: If True, show DEBUG level on stderr; otherwise INFO.

    Returns:
        The root slicefoundry logger.
    """
    ensure_data_dir()

    logger = logging.getLogger("slicefoundry")
    logger.setLevel(logging.DEBUG)

    # Clear any existing handlers
    logger.handlers.clear()

    # File handler - always debug level
    log_file = get_logs_dir() / f"slicefoundry_{datetime.now():%Y%m%d}.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # stderr handler - respects verbose flag
    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setLevel(logging.DEBUG if verbose else logging.WARNING)
    stderr_formatter = logging.Formatter("%(levelname)s: %(message)s")
    stderr_handler.setFormatter(stderr_formatter)
    logger.addHandler(stderr_handler)

    return logger


# =============================================================================
# Configuration Loading
# =============================================================================

def _load_toml(path: Path) -> dict:
    """Load a TOML file, handling Python version differences."""
    import sys
    if sys.version_info >= (3, 11):
        import tomllib
        with open(path, "rb") as f:
            return tomllib.load(f)
    else:
        import tomli
        with open(path, "rb") as f:
            return tomli.load(f)


def load_config(project_path: Optional[Path] = None) -> SliceFoundryConfig:
    """
    Load SliceFoundry configuration.

    Configuration is loaded from (in order of precedence):
    1. slicefoundry.toml in the project directory (if provided)
    2. ~/.slicefoundry/config.toml (global config)
    3. Default values

    Args:
        project_path: Optional path to a project directory containing slicefoundry.toml

    Returns:
        Merged configuration.
    """
    config_data = {}

    # Load global config if it exists
    global_config = get_config_path()
    if global_config.exists():
        try:
            config_data = _load_toml(global_config)
        except Exception as e:
            logging.getLogger("slicefoundry").warning(
                f"Failed to load global config: {e}"
            )

    # Load project config if it exists
    if project_path:
        project_config = Path(project_path) / "slicefoundry.toml"
        if project_config.exists():
            try:
                project_data = _load_toml(project_config)
                # Merge project config over global config
                config_data = _deep_merge(config_data, project_data)
            except Exception as e:
                logging.getLogger("slicefoundry").warning(
                    f"Failed to load project config: {e}"
                )

    # Parse into config model
    return SliceFoundryConfig.model_validate(config_data)


def save_config(config: SliceFoundryConfig, path: Optional[Path] = None) -> None:
    """
    Save configuration to a TOML file.

    Args:
        config: Configuration to save
        path: Path to save to (defaults to global config)
    """
    if path is None:
        ensure_data_dir()
        path = get_config_path()

    # Convert to dict and format as TOML
    data = config.model_dump()
    toml_content = _dict_to_toml(data)

    path.write_text(toml_content, encoding="utf-8")


def _deep_merge(base: dict, override: dict) -> dict:
    """Deep merge two dictionaries, with override taking precedence."""
    result = base.copy()

    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value

    return result


def _dict_to_toml(data: dict, prefix: str = "") -> str:
    """Convert a dictionary to TOML format."""
    lines = []

    # First, handle simple key-value pairs
    for key, value in data.items():
        if not isinstance(value, dict):
            lines.append(f"{key} = {_toml_value(value)}")

    # Then handle nested sections
    for key, value in data.items():
        if isinstance(value, dict):
            section = f"{prefix}{key}" if prefix else key
            lines.append("")
            lines.append(f"[{section}]")
            for nested_key, nested_value in value.items():
                if isinstance(nested_value, dict):
                    # Handle nested dicts as inline tables
                    inline = ", ".join(
                        f"{k} = {_toml_value(v)}" for k, v in nested_value.items()
                    )
                    lines.append(f"{nested_key} = {{ {inline} }}")
                else:
                    lines.append(f"{nested_key} = {_toml_value(nested_value)}")

    return "\n".join(lines) + "\n"


def _toml_value(value) -> str:
    """Convert a Python value to TOML representation."""
    if isinstance(value, bool):
        return "true" if value else "false"
    elif isinstance(value, str):
        return f'"{value}"'
    elif isinstance(value, (int, float)):
        return str(value)
    elif isinstance(value, list):
        items = ", ".join(_toml_value(v) for v in value)
        return f"[{items}]"
    elif isinstance(value, dict):
        items = ", ".join(f"{k} = {_toml_value(v)}" for k, v in value.items())
        return f"{{ {items} }}"
    else:
        return f'"{value}"'


# =============================================================================
# Git Utilities
# =============================================================================

def get_git_commit(path: Optional[Path] = None) -> Optional[str]:
    """
    Get the current git commit hash for a directory.

    Args:
        path: Directory to check (defaults to cwd)

    Returns:
        Short commit hash or None if not a git repo.
    """
    import subprocess

    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=path or Path.cwd(),
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass

    return None
