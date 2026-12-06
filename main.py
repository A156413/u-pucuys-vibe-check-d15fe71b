#!/usr/bin/env python3
"""Vibe Check — one sentence that names this codebase's energy.

This program has a single job: keep the entry line exactly as written and
hand it out in whatever form the caller asks for. The line itself is a
constant here; this file only knows how to print it, store a copy of it
under /output, and sanity-check its shape.
"""

from __future__ import annotations

import os
import sys

ENTRY = "My codebase gives off 'a 40-line Python script cosplaying as enterprise software, complete with a validation suite for one sentence' energy."

OUTPUT_PATH = "/output/entry.txt"


def entry_line() -> str:
    """Return the entry line, verbatim."""
    return ENTRY


def describe(text: str) -> dict:
    """Count the line's basic dimensions for --list output."""
    return {
        "characters": len(text),
        "words": len(text.split()),
        "periods": text.count("."),
    }


def check_line(text: str) -> list[str]:
    """Validate the entry line; return a list of problems (empty = valid).

    Rules: 1-199 characters, exactly one sentence, no leading or trailing
    whitespace, and no line breaks anywhere inside the line.
    """
    problems: list[str] = []
    if not 1 <= len(text) <= 199:
        problems.append(f"length {len(text)} is outside 1-199 characters")
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("contains a line break")
    if text.count(".") != 1 or not text.endswith("."):
        problems.append("must be exactly one sentence ending with a period")
    return problems


def store(text: str, path: str = OUTPUT_PATH) -> None:
    """Write the line to path as UTF-8 bytes and set mode 0644."""
    data = text.encode("utf-8")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    os.chmod(path, 0o644)


def confirm_stored(text: str, path: str = OUTPUT_PATH) -> bool:
    """Read the file back and confirm its bytes match the line exactly."""
    with open(path, "rb") as handle:
        return handle.read() == text.encode("utf-8")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    line = entry_line()

    if "--check" in args:
        problems = check_line(line)
        if problems:
            for problem in problems:
                print(f"invalid: {problem}", file=sys.stderr)
            return 1
        print("valid: one sentence, "
              f"{len(line)} characters")
        return 0

    if "--list" in args:
        stats = describe(line)
        print(f"characters: {stats['characters']}")
        print(f"words: {stats['words']}")
        print(f"periods: {stats['periods']}")
        print(line)
        return 0

    print(line)
    store(line)
    if not confirm_stored(line):
        print(f"error: {OUTPUT_PATH} does not match the entry line",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
