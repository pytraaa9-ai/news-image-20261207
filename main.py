"""Publish the make.fun news-image-20261207 entry image.

This program is the entrypoint of the repository. It takes the
pre-rendered front page stored next to it as ``entry.png`` and writes
an exact copy to the output directory chosen by the
``MAKEFUN_OUTPUT_DIR`` environment variable (``/output`` when the
variable is unset). Before reporting success it re-reads the copy and
compares both its length and its SHA-256 digest with the source, so a
partial or altered write can never pass silently.

The program does no network access, reads nothing outside its own
directory, and contains no randomness: the same input always yields
the same output bytes.
"""

import hashlib
import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def die(reason):
    print(f"error: {reason}", file=sys.stderr)
    raise SystemExit(1)


def read_source(path):
    try:
        return Path(path).read_bytes()
    except OSError as exc:
        die(f"cannot read {path}: {exc}")


def write_copy(path, payload):
    try:
        Path(path).write_bytes(payload)
    except OSError as exc:
        die(f"cannot write {path}: {exc}")


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    payload = read_source(source)

    if payload[:8] != PNG_MAGIC:
        die(f"{source} is not a PNG file")

    source_digest = hashlib.sha256(payload).hexdigest()

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        die(f"cannot create output directory {out_dir}: {exc}")

    target = out_dir / "entry.png"
    write_copy(target, payload)

    written = read_source(target)
    if len(written) != len(payload):
        die(f"size mismatch: {target} is {len(written)} bytes, "
            f"expected {len(payload)}")
    if hashlib.sha256(written).hexdigest() != source_digest:
        die(f"SHA-256 mismatch for {target}")

    print(f"published {target} ({len(payload)} bytes, "
          f"sha256 {source_digest})")


if __name__ == "__main__":
    main()
