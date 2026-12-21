from __future__ import annotations

import argparse
import os
from typing import List, Optional

from . import scan as scan
from .constants import VERSION
from .interactive import run_checked
from .menu import main_menu

def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="Ouser",
        description="Public username presence check",
    )
    parser.add_argument(
        "--version", action="store_true",
        help="Print the version and exit")
    parser.add_argument(
        "--scan", metavar="USER",
        help="Check one username and save a report")
    parser.add_argument(
        "--card", metavar="USER",
        help="Check one username and print the confidence card")
    parser.add_argument(
        "-o", "--output", metavar="DIR",
        help="Directory for the report files")
    parser.add_argument(
        "--threads", type=int, default=10,
        help="Concurrent checks, from 1 to 20")
    args = parser.parse_args(argv)
    if args.version:
        print(f"Ouser {VERSION}")
        return 0
    if args.output:
        scan._output_dir = os.path.expanduser(args.output)
    if args.card or args.scan:
        workers = max(1, min(20, args.threads or 10))
        return run_checked(args.card or args.scan, workers, save=True)
    main_menu()
    return 0
