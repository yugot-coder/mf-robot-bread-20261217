#!/usr/bin/env python3
"""Ship the pre-rendered entry.png to /output/entry.png (stdlib only)."""
import os
import shutil
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print(f"entry.png not found next to main.py: {src}", file=sys.stderr)
        return 1
    for out_dir in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(out_dir, exist_ok=True)
            dst = os.path.join(out_dir, "entry.png")
            shutil.copyfile(src, dst)
            print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")
            return 0
        except OSError as exc:
            print(f"cannot write to {out_dir}: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
