"""CLI for sec-openapi-diff."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import diff_openapi


def build_parser():
    p = argparse.ArgumentParser(
        prog="sec-openapi-diff", description="Detect breaking OpenAPI changes."
    )
    p.add_argument("old", type=Path)
    p.add_argument("new", type=Path)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-breaking", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        old = json.loads(args.old.read_text(encoding="utf-8"))
        new = json.loads(args.new.read_text(encoding="utf-8"))
        report = diff_openapi(old, new)
        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            for finding in report["findings"]:
                print(
                    f"{'BREAKING' if finding['breaking'] else 'info'} "
                    f"{finding['rule']} {finding['location']}: {finding['message']}"
                )
            print(f"breaking: {report['breaking']}")
        return 1 if args.fail_on_breaking and not report["ok"] else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
