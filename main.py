#!/usr/bin/env python3
"""Write the Wi-Fi excuse entry to /output/entry.txt."""

import argparse
import os
import sys

ENTRY = "My Wi-Fi didn't drop the connection. It just needed space to think about what my 47 open tabs said about me."
DEFAULT_OUTPUT_PATH = "/output/entry.txt"


def validate_entry(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("entry must be a non-empty string")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    # Revision 2: UTF-8 byte-length validation ensures the entry
    # encodes cleanly and its on-disk size is predictable.
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"entry is not valid UTF-8: {exc}") from exc
    if len(encoded) == 0:
        raise ValueError("entry must have non-zero UTF-8 byte length")
    if encoded.decode("utf-8") != text:
        raise ValueError("entry UTF-8 round-trip mismatch")
    return text


def write_entry(path, text):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.chmod(path, 0o644)
    # Revision 1: write-then-readback comparison guards against
    # truncated or corrupted output going unnoticed.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        readback = handle.read()
    if readback != text:
        raise OSError(
            f"readback mismatch: wrote {len(text)} characters, "
            f"read back {len(readback)} characters"
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the entry to a text file.")
    parser.add_argument("--output", default=DEFAULT_OUTPUT_PATH,
                        help="output path (default: %(default)s)")
    args = parser.parse_args(argv)
    try:
        entry = validate_entry(ENTRY)
        write_entry(args.output, entry)
    except (ValueError, OSError) as exc:
        print(f"error: failed to produce entry: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(entry)} characters to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
