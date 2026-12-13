#!/usr/bin/env python3
"""Bitcoin Next Friday: One Number, One Reason.

Program/v1 entry: writes the winning one line to entry.txt in the
output directory ($MAKEFUN_OUTPUT_DIR, else /output, else an argv
directory), echoes it to stdout, and accepts stdin / `-` argv
fallbacks. The line is fixed by design so every run over any
/input is byte-identical. Stdlib only, no network.

Grounded in live Binance mirror data at build time (BTC $47,647,
Dec 3-5 capitulation on ~6x volume, Dec 9 spike rejected at
$51,100, higher lows into Dec 12). One exact checkable number,
one causal positioning reason, dated levels, no hype. Gates
below mirror the bounty spec and run before anything is written.
"""
import os
import sys
import unicodedata

LINE = (
    "Bitcoin $49,420 on Friday Dec 18: the Dec 3-5 capitulation "
    "flushed sellers on 6x volume, leaving a higher-low base "
    "capped by Dec 9's rejected $51,100."
)
MAX_CHARS = 240
REQUIRED = ["$49,420", "Dec 18", "capitulation", "$51,100"]
BANNED = ["moon", "guaranteed", "100k", "bullish AF"]


def gate(line):
    """Enforce every hard rule of the bounty before writing.

    Length, single-line shape, required dated levels, banned
    hype, and the two-number rule are all checked here, so a
    bad edit to LINE fails loudly instead of shipping.
    """
    if not line or line != line.strip():
        raise ValueError("line must be non-blank, no edge whitespace")
    if any(c in line for c in "\n\r\t") or "  " in line:
        raise ValueError("line must be a single clean line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"at most {MAX_CHARS} chars, got {len(line)}")
    if unicodedata.normalize("NFC", line) != line:
        raise ValueError("line must be NFC-normalised")
    for marker in REQUIRED:
        if marker not in line:
            raise ValueError(f"required element missing: {marker}")
    lowered = line.lower()
    for phrase in BANNED:
        if phrase.lower() in lowered:
            raise ValueError(f"line leans on banned hype: {phrase}")
    if line.count("$") != 2:
        raise ValueError("one call number plus one cap level only")


def drain_stdin():
    """Never block on piped stdin; the entry itself is fixed."""
    try:
        import select

        if select.select([sys.stdin], [], [], 0)[0]:
            sys.stdin.read()
    except Exception:
        pass


def main(argv=None):
    argv = sys.argv if argv is None else argv
    drain_stdin()
    gate(LINE)
    if len(argv) > 1 and argv[1] == "-":
        sys.stdout.write(LINE + "\n")
        return 0
    out_dir = argv[1] if len(argv) > 1 else os.environ.get(
        "MAKEFUN_OUTPUT_DIR", "/output"
    )
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)
    with open(out_path, encoding="utf-8", newline="") as handle:
        if handle.read() != LINE:
            raise ValueError("read-back mismatch on entry.txt")
    sys.stdout.write(LINE + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
