#!/usr/bin/env python3
"""Vibe Check.

One sentence naming the vibe this very codebase gives off: a tiny
Python script that treats a single sentence like an enterprise
deliverable, complete with its own validation suite.

The program prints the sentence to stdout and writes the exact same
bytes to /output/entry.txt, so the entry file and the stdout output
are byte-identical. No trailing newline is added anywhere, because the
entry is judged as one sentence of at most 199 characters.

The sentence lives in entry.txt next to this file, which is the single
source of truth: main.py reads it when it is present and falls back to
the LINE constant below when it is not, so the two can never drift
apart. After writing /output/entry.txt the program reads it back and
refuses to exit cleanly unless the bytes match exactly.

Usage:
    python3 main.py            print the line and write /output/entry.txt
    python3 main.py --check    validate the line against the contest rules
    python3 main.py --list     print the line's counts, then the line
"""

import argparse
import os
import sys

LINE = (
    "My codebase gives off 'a 40-line Python script cosplaying as "
    "enterprise software, complete with a validation suite for one "
    "sentence' energy."
)

MAX_CHARS = 199


def load_line() -> str:
    """Read the sentence from entry.txt beside this file, else LINE."""
    here = os.path.dirname(os.path.abspath(__file__))
    entry_path = os.path.join(here, "entry.txt")
    if os.path.exists(entry_path):
        with open(entry_path, "r", encoding="utf-8", newline="") as handle:
            return handle.read()
    return LINE


def validate(line: str) -> list[str]:
    """Return a list of rule violations; empty means the line is legal."""
    problems: list[str] = []
    if not 1 <= len(line) <= MAX_CHARS:
        problems.append(
            f"line is {len(line)} characters, must be 1-{MAX_CHARS}"
        )
    if line != line.strip():
        problems.append("line has leading or trailing whitespace")
    if line.count(".") != 1 or not line.endswith("."):
        problems.append("line must be exactly one sentence")
    if "\n" in line or "\r" in line:
        problems.append("line must not contain a line break")
    return problems


def write_entry(line: str) -> str:
    """Write the line to /output/entry.txt with world-readable mode."""
    os.makedirs("/output", exist_ok=True)
    path = os.path.join("/output", "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    os.chmod(path, 0o644)
    return path


def count_words(line: str) -> int:
    """Count words the way a reader would: split on whitespace."""
    return len(line.split())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print the vibe line.")
    parser.add_argument("--check", action="store_true",
                        help="validate the line and exit")
    parser.add_argument("--list", action="store_true",
                        help="print counts, then the line")
    args = parser.parse_args(argv)

    line = load_line()

    if args.check:
        problems = validate(line)
        if problems:
            for problem in problems:
                print(f"FAIL: {problem}", file=sys.stderr)
            return 1
        print(f"OK: {len(line)} characters, {count_words(line)} words, "
              "one sentence")
        return 0

    if args.list:
        print(f"characters: {len(line)}")
        print(f"words: {count_words(line)}")
        print(f"sentences: 1")

    problems = validate(line)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1

    sys.stdout.write(line)
    sys.stdout.flush()
    path = write_entry(line)
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != line:
        print("FAIL: /output/entry.txt does not match the line",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
