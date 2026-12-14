#!/usr/bin/env python3
"""Render an operator-reviewed Periscope checkpoint without inferring facts.

Usage: python3 scripts/render_checkpoint.py input.json [--output path.md]
The script performs no network requests, reads the specified file only, and writes
nothing unless --output is supplied.
"""
import argparse
import json
import sys
from pathlib import Path

REQUIRED = ("anchor", "route", "discovery", "bearing", "bearing_reason", "next_move")
BEARINGS = {"on course", "adjacent", "tangent", "proposed pivot"}


def render(data):
    if not isinstance(data, dict):
        raise ValueError("Checkpoint must be a JSON object")
    unknown = set(data) - set(REQUIRED) - {"options"}
    missing = [key for key in REQUIRED if not isinstance(data.get(key), str) or not data[key].strip()]
    if unknown or missing:
        raise ValueError(f"Invalid fields: unknown={sorted(unknown)}, missing={missing}")
    if data["bearing"] not in BEARINGS:
        raise ValueError("bearing must be one of: " + ", ".join(sorted(BEARINGS)))
    options = data.get("options", [])
    if not isinstance(options, list) or len(options) > 3 or any(not isinstance(x, str) or not x.strip() for x in options):
        raise ValueError("options must be 0-3 nonempty strings")
    # All content is supplied by the caller. No synthetic dates or decisions.
    parts = ["# Periscope checkpoint", "", f"**Anchor:** {data['anchor'].strip()}",
             "", f"**Route:** {data['route'].strip()}",
             "", f"**Discovery:** {data['discovery'].strip()}",
             "", f"**Bearing:** {data['bearing'].strip()} - {data['bearing_reason'].strip()}",
             "", f"**Next move:** {data['next_move'].strip()}"]
    if options:
        parts += ["", "**Other options:**"]
        parts += [f"- {option.strip()}" for option in options]
    return "\n".join(parts) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON with operator-reviewed facts")
    parser.add_argument("--output", type=Path, help="Write Markdown here; default stdout")
    args = parser.parse_args(argv)
    try:
        rendered = render(json.loads(args.input.read_text(encoding="utf-8")))
        if args.output:
            if args.output.exists():
                raise ValueError("Refusing to overwrite an existing checkpoint")
            if not args.output.parent.is_dir():
                raise ValueError("Output directory does not exist")
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
        return 0
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as error:
        print(f"Periscope checkpoint rejected: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
