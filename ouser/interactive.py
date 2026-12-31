from __future__ import annotations

import hashlib
import json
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
from .paths import _prepare_dir, _write_private, tool_home
from .scan import _stop_flag, run_scan
from .screen import clear
from .sites import get_sites, use_sites
from .store import _remember
from .summary import print_card, print_summary
from .ui import err, ok, print_header, row, section, warn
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
        if name not in accepted:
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
        return 1
    username = clean_username(raw)
    if not username:
        err("Enter a username such as owluser")
        return 2
    start = time.time()
    results = run_scan(username, workers=workers)
    elapsed = time.time() - start
    if _stop_flag.is_set():
        warn("Scan interrupted — showing partial results.")
    _remember(username, results, elapsed)
    if save:
        print_summary(username, results, elapsed)
        try:
            export_results(username, results, elapsed)
        except OSError as e:
            err(f"Not saved: {e}")
            return 1
    else:
        print_card(username, results)
    return 130 if _stop_flag.is_set() else 0


# ── Batch ─────────────────────────────────────────────────────────

def _progress_file(path: str) -> Path:
    """Where the progress of a list of names is kept."""
    key = hashlib.sha256(str(Path(path).expanduser().resolve()).encode()).hexdigest()[:16]
    return tool_home() / f"batch_{key}.json"


def load_progress(path: str) -> Dict[str, int]:
    """Names of this list that are done, and their confirmed pages."""
    try:
        done = json.loads(_progress_file(path).read_text(encoding="utf-8"))["done"]
        return {str(k): int(v) for k, v in done.items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def _save_progress(path: str, done: Dict[str, int]) -> None:
    _prepare_dir(str(tool_home()))
    _write_private(_progress_file(path), json.dumps({"list": str(path), "done": done}, indent=2))


def run_batch(path: str, workers: int, resume: bool) -> int:
    """Check every name of a file; an interrupted batch can go on later."""
    if requests is None:
        err("requests is not installed")
        return 1
    try:
        loaded = load_usernames(Path(path).expanduser().read_text(encoding="utf-8-sig", errors="replace"))
    except OSError as e:
        err(f"Cannot read {path}: {e.strerror or e}")
        return 1
    usernames = loaded["names"]
    if loaded["rejected"]:
        warn(f"Skipped {len(loaded['rejected'])} invalid name(s)")
    if loaded["truncated"]:
        warn(f"Stopped after {MAX_BATCH} names ({loaded['truncated']} left unread)")
    if not usernames:
        err("No usernames found in file.")
        return 1

    done = {k: v for k, v in load_progress(path).items() if k in usernames} if resume else {}
    section("Batch Configuration")
    row("Usernames", len(usernames), val_color=C.CYAN)
    if done:
        row("Already done", len(done), val_color=C.CYAN)
    row("Threads",   workers,        val_color=C.CYAN)
    print()

    interrupted = False
    try:
        for i, username in enumerate(usernames, 1):
            if username in done:
                continue
            print_header(f"[{i}/{len(usernames)}]  Scanning: @{username}")
            start = time.time()
            results = run_scan(username, workers=workers)
            elapsed = time.time() - start
            _remember(username, results, elapsed)
            if _stop_flag.is_set():
                interrupted = True
                break
            print_summary(username, results, elapsed)
            export_results(username, results, elapsed)
            done[username] = sum(r["status"] == "CONFIRMED" for r in results)
            _save_progress(path, done)
            print()
        if not interrupted:
            _progress_file(path).unlink(missing_ok=True)
    except OSError as e:
        err(f"Not saved: {e}")
        return 1

    print_header("Batch interrupted" if interrupted else "Batch Complete")
    section("Confirmed per Username")
    for uname, count in done.items():
        row(f"@{uname}", f"{count} confirmed", val_color=C.GREEN if count else C.DIM)
    if interrupted:
        warn(f"{len(usernames) - len(done)} name(s) left. Start the same list again to go on (--resume).")
    return 130 if interrupted else 0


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
    row("Platforms", len(get_sites()), val_color=C.CYAN)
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
    if not path or not Path(path).expanduser().is_file():
        err(f"File not found: {path}")
        return
    resume = False
    left = len(load_progress(path))
    if left:
        resume = input(color("  [»] ", C.YELLOW) +
                       color(f"{left} name(s) of this list are done. Go on from there? [Y/n]: ", C.WHITE)).strip().lower() != "n"
    w_raw = input(color("  [»] ", C.YELLOW) +
                  color("Threads per scan (1–15) [8]: ", C.WHITE)).strip()
    try:
        workers = max(1, min(15, int(w_raw))) if w_raw else 8
    except ValueError:
        workers = 8

    run_batch(path, workers, resume)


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


def module_sites():
    clear(); banner()
    print_header("Site List")
    row("Sites in use", len(get_sites()), val_color=C.CYAN)
    print()
    for site in get_sites():
        print("  " + color(site.category.ljust(10), C.DIM) + color(site.name.ljust(18), C.WHITE) + color(site.url, C.DIM))
    print()
    path = input(color("  [»] ", C.YELLOW) +
                 color("JSON file with your own sites (Enter = keep this list): ", C.WHITE)).strip()
    if path:
        try:
            ok(f"{use_sites(path)} site(s) in use until the program ends")
        except ValueError as e:
            err(str(e))
