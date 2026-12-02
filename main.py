"""Where the GPS Finally Gives Up.

One line, spoken by the device itself -- the moment the GPS stops
pretending it knows where you are and finally admits defeat.
Python 3.13, standard library only, no network.
"""

import os
import sys
from pathlib import Path

# The line itself: the GPS talking, not a description of the GPS.
GPS_FAREWELL = "Recalculating\u2026 no. I quit. You're on your own from here."

# Every run must produce byte-identical output.
ENTRY_BYTES = (GPS_FAREWELL + "\n").encode("utf-8")

DEFAULT_OUTPUT_DIR = Path("/output")
DEFAULT_OUTPUT_NAME = "entry.txt"


def _env_value(name):
    """Return a stripped env var value, or None when unset/blank."""
    value = os.environ.get(name)
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def _path_from_entry_out(raw):
    """ENTRY_OUT may name a file or a directory."""
    target = Path(raw)
    if target.is_dir():
        return target / DEFAULT_OUTPUT_NAME
    return target


def resolve_output_path():
    """Pick where the entry goes.

    Priority: ENTRY_OUT (file or dir) -> MAKEFUN_OUTPUT_DIR
    -> /output/entry.txt. The cwd fallback lives in write_entry.
    """
    entry_out = _env_value("ENTRY_OUT")
    if entry_out is not None:
        return _path_from_entry_out(entry_out)

    out_dir = _env_value("MAKEFUN_OUTPUT_DIR")
    if out_dir is not None:
        return Path(out_dir) / DEFAULT_OUTPUT_NAME

    return DEFAULT_OUTPUT_DIR / DEFAULT_OUTPUT_NAME


def _attempt_write(destination):
    """Try writing the entry to one path; return True on success."""
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(ENTRY_BYTES)
    except (OSError, PermissionError):
        return False
    return True


def write_entry():
    """Write the entry, falling back to the cwd as a last resort."""
    primary = resolve_output_path()
    if _attempt_write(primary):
        return primary
    fallback = Path.cwd() / DEFAULT_OUTPUT_NAME
    if _attempt_write(fallback):
        return fallback
    print("error: could not write entry anywhere", file=sys.stderr)
    return None


def main():
    destination = write_entry()
    if destination is None:
        return 1
    sys.stdout.write(GPS_FAREWELL + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
