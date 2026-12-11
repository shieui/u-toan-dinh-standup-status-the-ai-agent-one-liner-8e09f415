"""Standup Status: The AI Agent One-Liner.

Writes one funny, fresh status update an AI agent would give at the
daily standup to <output dir>/entry.txt. Deterministic, stdlib only, no
network, no external binaries.
"""

import os
import sys

LINE = (
    "Shipped: auth retry, 3 attempts, 0 crashes. "
    "Today: the test that only fails on Fridays. "
    "Blocked: my own PR \u2014 I wrote it, reviewed it, "
    "still can't merge it."
)

MIN_LEN = 1
MAX_LEN = 200


def validate(line: str) -> None:
    """Fail loudly unless the entry is one non-blank line of 1-200 chars."""
    if not isinstance(line, str):
        raise TypeError(f"entry must be a string, got {type(line).__name__}")
    if not MIN_LEN <= len(line) <= MAX_LEN:
        raise ValueError(
            f"entry must be {MIN_LEN}-{MAX_LEN} chars, got {len(line)}"
        )
    if not line.strip():
        raise ValueError("entry must not be blank or whitespace-only")
    if line != line.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")


def output_dir() -> str:
    """Honor MAKEFUN_OUTPUT_DIR, falling back to the historic /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def run() -> int:
    """Validate, write and verify the entry; 0 on success, 2 on bad input/IO."""
    try:
        validate(LINE)
        out_dir = output_dir()
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
        payload = (LINE + "\n").encode("utf-8")
        with open(path, "wb") as f:
            f.write(payload)
        with open(path, "rb") as f:
            written = f.read()
        if written != payload:
            raise RuntimeError(
                f"read-back mismatch: wrote {len(payload)} bytes, "
                f"read back {len(written)} bytes"
            )
    except (ValueError, TypeError, RuntimeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {path} ({len(LINE)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
