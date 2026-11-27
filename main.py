#!/usr/bin/env python3
"""One word describing an ex.

Writes the fixed word to /output/entry.txt, or to the path given as the
first argument, or to $OUTPUT_PATH. Deterministic: no network, no clock,
no randomness. The competition gate is 1 to 111 characters, exactly one
word, spelled correctly, no punctuation, and the word must not be only
white space.
"""

import os
import sys
from pathlib import Path

WORD = "Unsubscribed"

MIN_LENGTH = 1
MAX_LENGTH = 111
FALLBACK_PATH = "/output/entry.txt"


class WordEntry:
    """One competition word, with the gate it has to pass and the write."""

    def __init__(self, word: str) -> None:
        self.word = word

    def char_count(self) -> int:
        return len(self.word)

    def check_shape(self) -> None:
        """The word must be exactly one word, letters only, no punctuation."""
        if len(self.word.split()) != 1:
            raise ValueError("entry must be exactly one word")
        if not self.word.isalpha():
            raise ValueError("entry must be letters only, no punctuation")

    def validate(self) -> None:
        """Enforce the 1-111 character gate. Raises ValueError if it fails."""
        count = self.char_count()
        if count < MIN_LENGTH or count > MAX_LENGTH:
            raise ValueError(f"entry is {count} characters, outside 1-111")
        if not self.word.strip():
            raise ValueError("entry is only white space")
        self.check_shape()

    def store(self, path: Path) -> int:
        """Write the word exactly as it is, no trailing newline added.

        Returns the number of bytes written.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.word, encoding="utf-8")
        path.chmod(0o644)  # make.fun collects outputs as another user
        return len(self.word.encode("utf-8"))


def resolve_output_path(argv: list[str]) -> Path:
    """Pick the output path: argv[1], then $OUTPUT_PATH, then the default."""
    if len(argv) > 1:
        return Path(argv[1])
    env_path = os.environ.get("OUTPUT_PATH")
    if env_path:
        return Path(env_path)
    return Path(FALLBACK_PATH)


def run(argv: list[str]) -> int:
    entry = WordEntry(WORD)
    try:
        entry.validate()
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    target = resolve_output_path(argv)
    written = entry.store(target)
    print(f"wrote {written} bytes to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv))
