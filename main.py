#!/usr/bin/env python3
"""Publish one line about a cat and her hair ties as a text file."""

import os
import sys
import tempfile
from pathlib import Path

LINE = (
    "My cat Mabel drowns every hair tie in her water bowl, then fishes "
    "one out at bedtime and drops it, still dripping, on my pillow."
)
MIN_CHARS = 1
MAX_CHARS = 200
FILE_MODE = 0o644


def payload(text):
    """Validate the line and return its UTF-8 bytes, newline included."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(f"line must be {MIN_CHARS}-{MAX_CHARS} characters")
    if not text.strip():
        raise ValueError("line must contain visible characters")
    if text != text.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("line must be a single line without control characters")
    if any(ch in "\u2028\u2029\ufeff" for ch in text):
        raise ValueError("line must not contain line separators or a BOM")
    try:
        return (text + "\n").encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:
        raise ValueError("line must be encodable as UTF-8") from exc


def target_path():
    """Resolve entry.txt under MAKEFUN_OUTPUT_DIR, else /output."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured is not None and not configured.strip():
        raise ValueError("MAKEFUN_OUTPUT_DIR must not be blank when set")
    folder = Path(configured).expanduser() if configured else Path("/output")
    if folder.exists() and not folder.is_dir():
        raise NotADirectoryError(f"output folder is not a directory: {folder}")
    return folder / "entry.txt"


def write_atomically(path, data):
    """Write via a temporary sibling, fsync, chmod 0644, then rename."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".entry-", suffix=".tmp")
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            written = handle.write(data)
            if written != len(data):
                raise OSError(f"short write: {written} of {len(data)} bytes")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, FILE_MODE)
        os.replace(tmp, path)
        dir_fd = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def check_written(path, data):
    """Read the file back and confirm bytes and permissions match."""
    if path.is_symlink() or not path.is_file():
        raise OSError("entry.txt is not a regular file")
    mode = path.stat().st_mode & 0o777
    if mode != FILE_MODE:
        raise OSError(f"entry.txt mode is {mode:04o}, expected {FILE_MODE:04o}")
    stored = path.read_bytes()
    if stored != data:
        raise OSError(
            f"entry.txt holds {len(stored)} bytes, expected {len(data)}"
        )


def main():
    data = payload(LINE)
    path = target_path()
    write_atomically(path, data)
    check_written(path, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
