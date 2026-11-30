"""Command line for fx-amt."""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

from . import __version__
from .check import audit


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="fx-amt",
        description="Check that a local-currency amount equals the foreign amount times the exchange rate.",
    )
    p.add_argument("--version", action="version", version=f"fx-amt {__version__}")
    p.add_argument("file")
    p.add_argument("--foreign-col")
    p.add_argument("--rate-col")
    p.add_argument("--local-col")
    p.add_argument("--invert", action="store_true", help="treat local as foreign / rate (when the rate is quoted the other way)")
    p.add_argument("--tolerance", default="0.01", help="allowed difference (default 0.01)")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    try:
        findings, summary = audit(
            Path(a.file),
            foreign_col=a.foreign_col,
            rate_col=a.rate_col,
            local_col=a.local_col,
            invert=a.invert,
            tolerance=Decimal(a.tolerance),
        )
    except (OSError, ValueError, UnicodeDecodeError, InvalidOperation) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.format == "json":
        json.dump({"summary": summary, "findings": [f.__dict__ for f in findings]}, sys.stdout, indent=2, default=str)
        sys.stdout.write("\n")
    else:
        print(f"{summary['rows']} row(s): {summary['errors']} error(s), {summary['warnings']} warning(s)")
        for f in findings:
            print(f"  {f.line()}")
    errors = any(f.level == "error" for f in findings)
    warnings = any(f.level == "warning" for f in findings)
    if errors or (a.strict and warnings):
        return 1
    return 0
