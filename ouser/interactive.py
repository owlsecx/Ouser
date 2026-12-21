from __future__ import annotations

import time
from pathlib import Path
from typing import Dict, List

from . import store as store
from .banner import banner
from .clock import now_short
from .colours import C, color
from .constants import MAX_BATCH
from .deps import requests
from .export import export_results
from .scan import _stop_flag, run_scan
from .screen import clear
from .sites import get_sites
from .store import _remember
from .summary import print_card, print_summary
from .ui import err, print_header, row, section, warn
from .username import clean_username

def load_usernames(text: str) -> Dict:
    accepted: List[str] = []
    rejected: List[str] = []
    for line in text.splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#"):
            continue
        name = clean_username(raw)
        if not name:
            rejected.append(raw)
            continue
        accepted.append(name)
    extra = accepted[MAX_BATCH:]
    return {
        "names": accepted[:MAX_BATCH],
        "rejected": rejected,
        "truncated": len(extra),
    }


def run_checked(raw: str, workers: int, save: bool) -> int:
    if requests is None:
        err("requests is not installed")
        return 2
    username = clean_username(raw)
    if not username:
        err("Enter a username such as owluser")
        return 2
    start = time.time()
    results = run_scan(username, workers=workers)
    elapsed = time.time() - start
    _remember(username, results, elapsed)
    print_summary(username, results, elapsed)
    if save:
        export_results(username, results, elapsed)
    return 0


def module_single_scan():
    clear(); banner()
    print_header("Single Username Scan")
    warn("For authorized research only.")
    print()
    if requests is None:
        err("requests is not installed")
        return

    raw = input(color("  [»] ", C.YELLOW) +
                color("Username to scan: ", C.WHITE)).strip()
    username = clean_username(raw)
    if not username:
        err("Enter a username such as owluser")
        return

    w_raw = input(color("  [»] ", C.YELLOW) +
                  color("Threads (1–20) [10]: ", C.WHITE)).strip()
    try:
        workers = max(1, min(20, int(w_raw))) if w_raw else 10
    except ValueError:
        workers = 10

    section("Scan Starting")
    row("Username", username,  val_color=C.MAGENTA)
    row("Platforms", len(get_sites(username)), val_color=C.CYAN)
    row("Threads",  workers,   val_color=C.CYAN)
    row("Started",  now_short())
    print()

    start = time.time()
    results = run_scan(username, workers=workers)
    elapsed = time.time() - start
    if _stop_flag.is_set():
        warn("Scan interrupted — showing partial results.")
    _remember(username, results, elapsed)
    print_summary(username, results, elapsed)

    do_export = input(color("\n  [»] ", C.YELLOW) +
                      color("Export results? [y/N]: ", C.WHITE)).strip().lower()
    if do_export == "y":
        export_results(username, results, elapsed)


def module_batch_scan():
    clear(); banner()
    print_header("Batch Scan — Multiple Usernames")
    warn("For authorized research only. Limit is 100 names.")
    print()
    if requests is None:
        err("requests is not installed")
        return

    path = input(color("  [»] ", C.YELLOW) +
                 color("Usernames file path: ", C.WHITE)).strip()
    if not path or not Path(path).exists():
        err(f"File not found: {path}")
        return

    loaded = load_usernames(Path(path).read_text(encoding="utf-8", errors="replace"))
    usernames = loaded["names"]
    if loaded["rejected"]:
        warn(f"Skipped {len(loaded['rejected'])} invalid name(s)")
    if loaded["truncated"]:
        warn(f"Stopped after {MAX_BATCH} names ({loaded['truncated']} left unread)")
    if not usernames:
        err("No usernames found in file.")
        return

    w_raw = input(color("  [»] ", C.YELLOW) +
                  color("Threads per scan (1–15) [8]: ", C.WHITE)).strip()
    try:
        workers = max(1, min(15, int(w_raw))) if w_raw else 8
    except ValueError:
        workers = 8

    section("Batch Configuration")
    row("Usernames", len(usernames), val_color=C.CYAN)
    row("Threads",   workers,        val_color=C.CYAN)
    print()

    all_found: Dict[str, int] = {}

    for i, username in enumerate(usernames, 1):
        print_header(f"[{i}/{len(usernames)}]  Scanning: @{username}")
        start = time.time()
        results = run_scan(username, workers=workers)
        elapsed = time.time() - start
        confirmed = [r for r in results if r["status"] == "CONFIRMED"]
        all_found[username] = len(confirmed)
        _remember(username, results, elapsed)
        print_summary(username, results, elapsed)
        export_results(username, results, elapsed)
        print()
        if _stop_flag.is_set():
            warn("Batch interrupted.")
            break

    print_header("Batch Complete")
    section("Confirmed per Username")
    for uname, count in all_found.items():
        clr = C.GREEN if count else C.DIM
        row(f"@{uname}", f"{count} confirmed", val_color=clr)


def module_last_results():
    clear(); banner()
    print_header("Last Scan Results")
    if not store._last_username:
        warn("No scan has been run yet in this session.")
        return
    print_summary(store._last_username, store._last_results, store._last_elapsed)


def module_export():
    clear(); banner()
    print_header("Export Results")
    if not store._last_username:
        warn("No results to export. Run a scan first.")
        return
    section("Exporting")
    row("Username", store._last_username, val_color=C.MAGENTA)
    row("Results",  len(store._last_results))
    print()
    export_results(store._last_username, store._last_results, store._last_elapsed)


def module_card():
    clear(); banner()
    print_header("Confidence Card")
    if not store._last_username:
        warn("No scan has been run yet in this session.")
        return
    print_card(store._last_username, store._last_results)
