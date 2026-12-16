"""CLI for doc-bibtex-toolkit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import deduplicate, format_bibtex, parse_bibtex, render_apa, render_ieee


def build_parser():
    p = argparse.ArgumentParser(
        prog="doc-bibtex-toolkit", description="Parse, dedupe, and format BibTeX."
    )
    sub = p.add_subparsers(dest="command", required=True)
    parse_cmd = sub.add_parser("parse", help="parse to JSON")
    parse_cmd.add_argument("bib", type=Path)
    fmt = sub.add_parser("format", help="dedupe and reformat canonically")
    fmt.add_argument("bib", type=Path)
    fmt.add_argument("--output", "-o", type=Path, default=None)
    cite = sub.add_parser("cite", help="render citations")
    cite.add_argument("bib", type=Path)
    cite.add_argument("--style", choices=["apa", "ieee"], default="apa")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        entries = parse_bibtex(args.bib.read_text(encoding="utf-8"))
        if args.command == "parse":
            print(json.dumps(entries, indent=2))
            return 0
        if args.command == "format":
            output = format_bibtex(deduplicate(entries)["unique"])
            if args.output:
                args.output.write_text(output, encoding="utf-8")
                print(f"wrote {args.output}")
            else:
                sys.stdout.write(output)
            return 0
        renderer = render_apa if args.style == "apa" else render_ieee
        for entry in deduplicate(entries)["unique"]:
            print(renderer(entry))
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
