from __future__ import annotations

import argparse
import os
from typing import List, Optional

from . import scan as scan
from .constants import MAX_BATCH, VERSION
from .interactive import run_batch, run_checked
from .menu import main_menu
from .sites import sites_as_json, use_sites
from .ui import err


def cli_main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="Ouser",
        description="Public username presence check",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""examples:
  Ouser --scan owluser
  Ouser --scan owluser --threads 15 -o ./reports
  Ouser --batch names.txt
  Ouser --batch names.txt --resume
  Ouser --list-sites > sites.json      (edit it, then:)
  Ouser --scan owluser --sites sites.json

A site in the file has "name", "category", "url" with {u} for the name, and if
needed "missing" (text of a page without a user) and "check" (another address
that is asked instead).
Exit status: 0 = done, 1 = error, 2 = wrong use, 130 = interrupted.""",
    )
    parser.add_argument("--version", action="version", version=f"Ouser {VERSION}")
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--scan", metavar="USER", help="Check one username and save a report")
    what.add_argument("--card", metavar="USER", help="Check one username and print the confidence card")
    what.add_argument("--batch", metavar="FILE", help=f"Check the usernames of a file, one per line (at most {MAX_BATCH})")
    what.add_argument("--list-sites", action="store_true", help="Print the site list as JSON")
    parser.add_argument("--resume", action="store_true", help="With --batch: leave out the names that are done")
    parser.add_argument("--sites", metavar="FILE", help="Use the sites of this JSON file")
    parser.add_argument("-o", "--output", metavar="DIR", help="Directory for the report files")
    parser.add_argument("--threads", type=int, default=10, help="Concurrent checks, from 1 to 20")
    args = parser.parse_args(argv)

    if not 1 <= args.threads <= 20:
        parser.error("--threads: 1 to 20")
    if args.resume and not args.batch:
        parser.error("--resume belongs to --batch")
    if args.sites:
        try:
            use_sites(args.sites)
        except ValueError as e:
            err(str(e))
            return 1
    if args.output:
        scan._output_dir = os.path.expanduser(args.output)
    if args.list_sites:
        print(sites_as_json(), end="")
        return 0
    if args.batch:
        return run_batch(args.batch, args.threads, args.resume)
    if args.card or args.scan:
        return run_checked(args.card or args.scan, args.threads, save=bool(args.scan))
    main_menu()
    return 0
