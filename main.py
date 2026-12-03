#!/usr/bin/env python3
"""Wallet horoscope entry for the make.fun bounty.

The program writes exactly one line to ``entry.txt`` inside the
output directory: next week's horoscope for a crypto wallet. Six
months of waiting end in an airdrop that costs more in gas to claim
than the airdrop itself is worth.

Everything here is standard library only, deterministic, and offline:
the same run always produces the same single line of text.
"""

import os
import sys
from pathlib import Path


HOROSCOPE_LINE = (
    "Next week your six-month airdrop finally lands, and the gas to "
    "claim it costs more than the airdrop."
)

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 140
GATE_MAX_WORDS = 20


class EntryGateError(ValueError):
    """Raised when the horoscope line breaks the competition's entry gate."""


def resolve_output_dir():
    """Return the directory entry.txt belongs in.

    The harness may point us elsewhere through MAKEFUN_OUTPUT_DIR;
    otherwise the entry lands in /output.
    """
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if not chosen:
        chosen = "/output"
    return Path(chosen)


def check_gate(line):
    """Validate one entry line against the competition gate.

    The gate allows UTF-8 text of 1 to 140 characters, not only white
    space, on a single line of at most 20 words. A line fails when it
    is empty, blank, too long, split across lines, or wordy.
    """
    if not isinstance(line, str):
        raise EntryGateError("entry must be text, not %s" % type(line).__name__)
    if "\n" in line or "\r" in line:
        raise EntryGateError("entry must be a single line")
    if not line.strip():
        raise EntryGateError("entry must not be only white space")
    if not GATE_MIN_CHARS <= len(line) <= GATE_MAX_CHARS:
        raise EntryGateError(
            "entry is %d characters, gate allows %d to %d"
            % (len(line), GATE_MIN_CHARS, GATE_MAX_CHARS)
        )
    words = line.split()
    if len(words) > GATE_MAX_WORDS:
        raise EntryGateError(
            "entry is %d words, gate allows at most %d"
            % (len(words), GATE_MAX_WORDS)
        )
    if "  " in line:
        raise EntryGateError("entry must not contain doubled spaces")
    if not line[0].isupper():
        raise EntryGateError("entry must start with a capital letter")
    return line


def build_entry():
    """Return the horoscope line after it passes its own gate check."""
    return check_gate(HOROSCOPE_LINE)


def write_entry(output_dir, line):
    """Write the validated line to entry.txt under output_dir."""
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / "entry.txt"
    target_file.write_text(line + "\n", encoding="utf-8")
    return target_file


def summarise(line):
    """Return a short human-readable summary of the finished entry."""
    words = line.split()
    return "%d characters, %d words, one line" % (len(line), len(words))


def main(argv=None):
    """Build the entry, check it, write it, and report what happened."""
    del argv  # no command line arguments are used
    try:
        line = build_entry()
        target = write_entry(resolve_output_dir(), line)
    except EntryGateError as problem:
        print("gate check failed: %s" % problem, file=sys.stderr)
        return 1
    print("wrote %s (%s)" % (target, summarise(line)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
