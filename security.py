#!/usr/bin/env python3
"""
Security utilities for Document Skills MCP Server
Provides path validation, subprocess safety, and input sanitization.
"""

import os
import subprocess
from pathlib import Path


# Default allowed directories - can be configured via environment variables
# Broader access for MCP server to handle various user workflows
DEFAULT_ALLOWED_DIRS = [
    Path("/home/willard"),           # Full home directory access
    Path("/home/claude"),            # Claude Desktop / RioRock environment
    Path("/media/willard"),          # Mounted drives/media access
    Path("/mnt/user-data"),          # User data mounts (includes /mnt/user-data/uploads)
    Path("/tmp"),                    # Temporary files (broad access for MCP operations)
    Path("/var/app/uploads"),        # Legacy upload directory
]

# Load allowed directories from environment
ALLOWED_DIRS_ENV = os.environ.get("DOCUMENT_SKILLS_ALLOWED_DIRS")
if ALLOWED_DIRS_ENV:
    ALLOWED_DIRS = [Path(d.strip()) for d in ALLOWED_DIRS_ENV.split(":") if d.strip()]
else:
    ALLOWED_DIRS = DEFAULT_ALLOWED_DIRS


class SecurityError(Exception):
    """Raised when a security validation fails."""

    pass


def validate_path(
    file_path: str | Path,
    allowed_dirs: list[Path] | None = None,
    must_exist: bool = False,
    allowed_extensions: list[str] | None = None,
) -> Path:
    """
    Validate that a file path is safe to access.

    Args:
        file_path: Path to validate
        allowed_dirs: List of allowed directories (defaults to ALLOWED_DIRS)
        must_exist: If True, path must exist
        allowed_extensions: If provided, validates file extension

    Returns:
        Resolved Path object

    Raises:
        SecurityError: If path is unsafe
    """
    if allowed_dirs is None:
        allowed_dirs = ALLOWED_DIRS

    try:
        # Convert to Path and resolve to absolute path
        path = Path(file_path).resolve()
    except (ValueError, RuntimeError) as e:
        raise SecurityError(f"Invalid path: {file_path}") from e

    # Check for directory traversal in parts
    if ".." in path.parts:
        raise SecurityError(f"Directory traversal detected: {file_path}")

    # Ensure path is within allowed directories
    is_allowed = False
    for allowed_dir in allowed_dirs:
        try:
            allowed_dir_resolved = allowed_dir.resolve()
            # Check if path is relative to allowed directory
            path.relative_to(allowed_dir_resolved)
            is_allowed = True
            break
        except ValueError:
            continue

    if not is_allowed:
        raise SecurityError(f"Access denied: {file_path} is not in allowed directories")

    # Check existence if required
    if must_exist and not path.exists():
        raise SecurityError(f"File not found: {file_path}")

    # Validate extension if provided
    if allowed_extensions and path.suffix.lower() not in allowed_extensions:
        raise SecurityError(
            f"Invalid file type: {path.suffix}. "
            f"Allowed: {', '.join(allowed_extensions)}"
        )

    return path


def safe_subprocess_run(
    cmd: list[str], timeout: int = 30, **kwargs
) -> subprocess.CompletedProcess:
    """
    Safely run a subprocess command with timeout and error handling.

    Args:
        cmd: Command to run as list of strings
        timeout: Maximum execution time in seconds
        **kwargs: Additional arguments to subprocess.run()

    Returns:
        CompletedProcess instance

    Raises:
        SecurityError: If command execution fails or times out
    """
    # Ensure shell=False (default, but explicit for security)
    kwargs["shell"] = False

    # Set defaults for safe execution
    kwargs.setdefault("capture_output", True)
    kwargs.setdefault("text", True)

    try:
        result = subprocess.run(cmd, timeout=timeout, **kwargs)
        return result
    except subprocess.TimeoutExpired as e:
        raise SecurityError(f"Command timed out after {timeout} seconds") from e
    except FileNotFoundError as e:
        raise SecurityError(f"Command not found: {cmd[0]}") from e
    except Exception as e:
        raise SecurityError("Command execution failed") from e


def validate_page_ranges(pages: str) -> list[int]:
    """
    Validate and parse page range string.

    Args:
        pages: Page range like "1-5,7,10-12"

    Returns:
        List of page numbers (0-indexed)

    Raises:
        SecurityError: If format is invalid
    """
    page_nums = []

    try:
        for part in pages.split(","):
            part = part.strip()
            if not part:
                continue

            if "-" in part:
                start, end = part.split("-", 1)
                start_num = int(start)
                end_num = int(end)

                # Validate range
                if start_num < 1 or end_num < 1:
                    raise ValueError("Page numbers must be positive")
                if start_num > end_num:
                    raise ValueError(f"Invalid range: {start_num}-{end_num}")
                if end_num - start_num > 1000:
                    raise ValueError("Page range too large (max 1000 pages)")

                page_nums.extend(range(start_num - 1, end_num))
            else:
                page_num = int(part)
                if page_num < 1:
                    raise ValueError("Page numbers must be positive")
                page_nums.append(page_num - 1)

    except ValueError as e:
        raise SecurityError(f"Invalid page range format: {pages}. Error: {e}") from e

    # Limit total pages
    if len(page_nums) > 1000:
        raise SecurityError("Too many pages requested (max 1000)")

    return page_nums


def validate_track_changes(value: str) -> str:
    """
    Validate track_changes parameter.

    Args:
        value: One of "accept", "reject", "all"

    Returns:
        Validated value

    Raises:
        SecurityError: If value is invalid
    """
    valid_options = ["accept", "reject", "all"]
    if value not in valid_options:
        raise SecurityError(
            f"Invalid track_changes value: {value}. "
            f"Must be one of: {', '.join(valid_options)}"
        )
    return value


def validate_cols(value: int) -> int:
    """
    Validate cols parameter for thumbnail grids.

    Args:
        value: Number of columns

    Returns:
        Validated value

    Raises:
        SecurityError: If value is out of range
    """
    if not isinstance(value, int) or value < 1 or value > 20:
        raise SecurityError(f"Invalid cols value: {value}. Must be between 1 and 20")
    return value


def sanitize_error_message(error: Exception, debug: bool = False) -> str:
    """
    Sanitize error messages to avoid information disclosure.

    Args:
        error: Exception to sanitize
        debug: If True, include more details (for development only)

    Returns:
        Safe error message
    """
    if debug:
        return f"Error: {type(error).__name__}: {error!s}"

    # Return generic message for production
    if isinstance(error, SecurityError):
        return f"Security error: {error!s}"

    return "Error: Operation failed"


def safe_extract_zip(zip_path: Path, output_dir: Path) -> None:
    """
    Safely extract ZIP file preventing path traversal (ZIP slip).

    Args:
        zip_path: Path to ZIP file
        output_dir: Directory to extract to

    Raises:
        SecurityError: If ZIP contains unsafe paths
    """
    import zipfile

    output_path = output_dir.resolve()
    output_path.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path) as zf:
        for member in zf.namelist():
            # Resolve member path
            member_path = (output_path / member).resolve()

            # Ensure it's within output directory
            try:
                member_path.relative_to(output_path)
            except ValueError as e:
                raise SecurityError(
                    f"Unsafe ZIP member detected (path traversal): {member}"
                ) from e

            # Extract individual file
            zf.extract(member, output_path)
