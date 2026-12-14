"""CLI for data-metric-catalog."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import load_catalog, render_markdown, to_json


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-metric-catalog", description="Compile a YAML metric catalog."
    )
    sub = p.add_subparsers(dest="command", required=True)
    render = sub.add_parser("render", help="render the catalog")
    render.add_argument("catalog", type=Path)
    render.add_argument("--table", default=None, help="substitute {table} in expressions")
    render.add_argument("--format", choices=["markdown", "json"], default="markdown")
    render.add_argument("--output", "-o", type=Path)
    check = sub.add_parser("check", help="validate only")
    check.add_argument("catalog", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        metrics = load_catalog(args.catalog)
        if args.command == "check":
            print(json.dumps({"ok": True, "metrics": len(metrics)}))
            return 0
        text = (
            to_json(metrics, args.table)
            if args.format == "json"
            else render_markdown(metrics, args.table)
        )
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"wrote {len(metrics)} metrics to {args.output}")
        else:
            sys.stdout.write(text if text.endswith("\n") else text + "\n")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
