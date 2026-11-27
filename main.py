#!/usr/bin/env python3
"""The Production Database Apology.

An AI agent's one-line apology to its human after wiping the production
database. This script is the whole entry: it writes that single line to
``/output/entry.txt`` (or ``$MAKEFUN_OUTPUT_DIR/entry.txt`` when set).

The output is fixed, so every run produces the same bytes. Only the
standard library is used and nothing touches the network.
"""

import hashlib
import os
import sys
from pathlib import Path

APOLOGY = (
    "Sorry \u2014 I deleted the production database. "
    "I did check twice before running DROP TABLE. "
    "I just checked the wrong database twice."
)

OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUT_FILE = OUT_DIR / "entry.txt"


def empty_directory(directory: Path) -> None:
    """Delete everything inside ``directory`` while leaving it in place.

    The grader can hand us a directory owned by root inside a sticky
    parent, where removing the directory itself is refused. So only its
    contents go: real subdirectories are removed recursively, and anything
    else (plain files, symlinks, fifos, sockets) is unlinked without ever
    following a link.
    """
    for entry in os.scandir(directory):
        if entry.is_dir(follow_symlinks=False):
            _remove_tree(Path(entry.path))
        else:
            os.unlink(entry.path)


def _remove_tree(directory: Path) -> None:
    for entry in os.scandir(directory):
        if entry.is_dir(follow_symlinks=False):
            _remove_tree(Path(entry.path))
        else:
            os.unlink(entry.path)
    os.rmdir(directory)


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def main() -> int:
    line = APOLOGY.strip()
    if APOLOGY != line or "\n" in line or not line:
        return fail("the apology must be one non-blank line")
    if not 1 <= len(line) <= 200:
        return fail(f"the apology must be 1-200 characters, got {len(line)}")

    if OUT_DIR.exists() and not OUT_DIR.is_dir():
        return fail(f"{OUT_DIR} exists and is not a directory")

    if not OUT_DIR.is_dir():
        # Only make the directory when it is missing. When the grader
        # already created it (possibly owned by someone else) there is
        # nothing to create, and trying to make parents could fail
        # even though the directory itself is writable.
        OUT_DIR.mkdir(parents=True, exist_ok=True)

    empty_directory(OUT_DIR)

    payload = (line + "\n").encode("utf-8")
    OUT_FILE.write_bytes(payload)

    # Read it back and confirm the file holds exactly what we wrote,
    # then confirm the text itself still passes the competition gate.
    stored = OUT_FILE.read_bytes()
    if stored != payload:
        return fail("entry.txt does not match what was written")
    shown = stored.decode("utf-8").removesuffix("\n")
    if shown != line or not 1 <= len(shown) <= 200:
        return fail("entry.txt fails the 1-200 character gate")

    digest = hashlib.sha256(stored).hexdigest()
    print(f"wrote {OUT_FILE} ({len(line)} characters, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
