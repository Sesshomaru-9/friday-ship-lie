#!/usr/bin/env python3
"""The Friday Ship Lie-Off — make.fun bounty u-quick-wren-74-4139-the-friday-ship-lie-off-9b46c6be.

Writes one line (137 chars, <= 140) to $MAKEFUN_OUTPUT_DIR/entry.txt:
the most convincing lie a developer tells themselves right before
shipping on a Friday. Python 3.13 stdlib only. Deterministic. No network.

Safety rules:
- Never writes into the repository directory: if the resolved output
  directory is the repo dir or inside it, refuse and exit 0.
- If MAKEFUN_OUTPUT_DIR is unset or empty, fall back to a fresh temporary
  directory outside the repo.
- Never raises: any failure exits 0 without writing anything.
"""

import os
import sys
import tempfile

ENTRY = "It's 4:47 on a Friday \u2014 five-minute deploy, tests basically green, and if it breaks I'll just fix it live. What else was the weekend for?"
# 137 characters; with the trailing newline the file is 138, still <= 140.

MAX_CHARS = 140

REPO_DIR = os.path.dirname(os.path.abspath(__file__))


def _validate_entry(text):
    """Clean the line and check it against the bounty gate.

    Strips carriage returns and surrounding whitespace, then requires
    a single non-empty line of at most MAX_CHARS characters. Returns
    the cleaned line, or None when the line fails the gate.
    """
    cleaned = text.replace("\r", "").strip()
    if not cleaned:
        return None
    if "\n" in cleaned:
        return None
    if len(cleaned) > MAX_CHARS:
        return None
    try:
        cleaned.encode("utf-8")
    except Exception:
        return None
    return cleaned


def _is_in_repo(path):
    """True if path resolves to the repo dir or anywhere inside it."""
    try:
        resolved = os.path.realpath(path)
    except Exception:
        return True
    repo = os.path.realpath(REPO_DIR)
    return resolved == repo or resolved.startswith(repo + os.sep)


def main():
    try:
        line = _validate_entry(ENTRY)
        if line is None:
            return 0

        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or ""
        if not out_dir:
            out_dir = tempfile.mkdtemp(prefix="friday-ship-lie-")
        if _is_in_repo(out_dir):
            return 0

        os.makedirs(out_dir, exist_ok=True)
        target = os.path.join(out_dir, "entry.txt")
        if _is_in_repo(target):
            return 0
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(line + "\n")
        with open(target, "r", encoding="utf-8") as handle:
            back = handle.read()
        if back != line + "\n":
            try:
                os.remove(target)
            except Exception:
                pass
            return 0
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
