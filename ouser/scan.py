from __future__ import annotations

import re
import secrets
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List

from .clock import now_short
from .colours import C, color
from .constants import VERSION
from .deps import requests
from .judge import Answer, cross_check, judge_profile
from .paths import default_report_dir
from .sites import Site, get_sites

HEADERS = {
    "User-Agent": f"Ouser/{VERSION} owlsec.org",
}



class _Flag:
    """Switch for the signal handler. threading.Event has a lock inside, and
    a second Ctrl+C during the first one would wait for it for ever."""

    def __init__(self):
        self._on = False

    def set(self):
        self._on = True

    def clear(self):
        self._on = False

    def is_set(self):
        return self._on


_stop_flag = _Flag()
_scanning = _Flag()
_print_lock = threading.Lock()
_output_dir: str = default_report_dir()

def safe_print(msg: str):
    with _print_lock:
        print(msg)

def _ask(url: str, timeout: int = 7) -> Answer:
    """Answer of a site; only the first half megabyte is read."""
    with requests.get(url, headers=HEADERS, timeout=(3.05, timeout), allow_redirects=True, stream=True) as reply:
        body, end = b"", time.monotonic() + timeout
        for part in reply.iter_content(65536):
            body += part
            if len(body) >= 1 << 19 or time.monotonic() > end:
                break
        try:
            text = body.decode(reply.encoding or "utf-8", errors="replace")
        except LookupError:
            text = body.decode("utf-8", errors="replace")
        return Answer(reply.status_code, reply.url or url, text)


# A name that nobody has, and what every site said about it
OTHER_NAME = "".join(secrets.choice("bcdfghjklmnpqrstvwxz") for _ in range(14))
_others: Dict[str, Answer] = {}
_other_locks: Dict[str, threading.Lock] = {}


def _ask_other(address: str) -> Answer:
    """Answer of a site to that name; asked once, also in a batch."""
    with _print_lock:
        lock = _other_locks.setdefault(address, threading.Lock())
    with lock:
        if address not in _others:
            try:
                _others[address] = _ask(address.replace("{u}", OTHER_NAME))
            except requests.exceptions.ConnectionError as e:
                # the subdomain of a user exists in DNS, that of nobody does not
                if "://{u}." in address and re.search(r"NameResolution|not known|No address", str(e)):
                    _others[address] = Answer(404, "", "")
                else:
                    return Answer(None, "", "")
            except (requests.RequestException, UnicodeError, ValueError):
                return Answer(None, "", "")
        return _others[address]


def check_site(site: Site, username: str) -> Dict:
    page = site.url.replace("{u}", username)
    result = {"name": site.name, "category": site.category, "url": page,
              "status": "ERROR", "http_code": None, "reason": "", "ts": now_short()}
    if _stop_flag.is_set():
        return {**result, "status": "SKIPPED"}
    if requests is None:
        return result
    if "://{u}." in site.url and not re.fullmatch(r"[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?", username):
        return {**result, "status": "NOT FOUND", "reason": "not possible as a name on this site"}
    address = site.check or site.url
    try:
        answer = _ask(address.replace("{u}", username))
    except requests.exceptions.Timeout:
        return {**result, "status": "TIMEOUT"}
    except (requests.RequestException, UnicodeError, ValueError):
        return result
    status, reason = judge_profile(username, answer, site.missing), ""
    if status == "CLAIMED":
        status, reason = cross_check(username, answer, _ask_other(address), OTHER_NAME, site.missing)
    return {**result, "status": status, "http_code": answer.code, "reason": reason, "ts": now_short(),
            "url": page if site.check else printable(answer.url)}


def printable(text: str) -> str:
    """Text of a site without control characters."""
    return "".join(ch if ch.isprintable() else "?" for ch in text)


def print_result(res: Dict):
    status = res["status"]
    name   = res["name"]
    url    = res["url"]
    code   = res.get("http_code")
    ts     = res["ts"]
    cat    = res.get("category", "")

    code_str = f" [{code}]" if code else ""

    if status == "CONFIRMED":
        safe_print(
            "  " + color("[✔]", C.GREEN) + "  " +
            color(name.ljust(20), C.GREEN + C.BOLD) +
            color(f"({cat})".ljust(12), C.DIM) +
            color(code_str.ljust(7), C.CYAN) +
            color(url, C.WHITE)
        )
    elif status == "WEAK":
        safe_print(
            "  " + color("[~]", C.YELLOW) + "  " +
            color(name.ljust(20), C.YELLOW) +
            color(f"({cat})".ljust(12), C.DIM) +
            color(code_str.ljust(7), C.YELLOW) +
            color(url, C.DIM)
        )
    elif status == "BLOCKED":
        safe_print(
            "  " + color("[!]", C.ORANGE) + "  " +
            color(name.ljust(20), C.ORANGE) +
            color("BLOCKED".ljust(12), C.ORANGE) +
            color(code_str, C.DIM)
        )
    elif status == "NOT FOUND":
        safe_print(
            "  " + color("[ ]", C.DIM) + "  " +
            color(name.ljust(20), C.DIM) +
            color(f"({cat})".ljust(12), C.DIM) +
            color(code_str.ljust(7), C.DIM)
        )
    elif status == "TIMEOUT":
        safe_print(
            "  " + color("[!]", C.ORANGE) + "  " +
            color(name.ljust(20), C.ORANGE) +
            color("TIMEOUT".ljust(12), C.ORANGE)
        )
    else:
        safe_print(
            "  " + color("[✘]", C.RED) + "  " +
            color(name.ljust(20), C.RED) +
            color("ERROR".ljust(12), C.RED)
        )

def run_scan(username: str, workers: int = 10) -> List[Dict]:
    _stop_flag.clear()
    _scanning.set()
    results: List[Dict] = []
    try:
        sites = get_sites()
        total = len(sites)
        done = [0]
        if total == 0:
            return results

        print("  " + color("[   ]", C.DIM) + "  " +
              color("Platform".ljust(20), C.DIM) +
              color("Category".ljust(12), C.DIM) +
              color("Code".ljust(7), C.DIM) +
              color("URL", C.DIM))
        print(color("  " + "─" * 58, C.DIM))

        start = time.time()
        with ThreadPoolExecutor(max_workers=workers) as ex:
            future_map = {
                ex.submit(check_site, site, username): site for site in sites
            }
            for fut in as_completed(future_map):
                if _stop_flag.is_set():
                    break
                res = fut.result()
                results.append(res)
                done[0] += 1
                print_result(res)
                if not sys.stdout.isatty():
                    continue
                pct = done[0] / total
                filled = int(pct * 30)
                bar = "█" * filled + "░" * (30 - filled)
                elapsed = time.time() - start
                with _print_lock:
                    print(
                        color(f"\r  [{bar}] ", C.CYAN) +
                        color(f"{done[0]}/{total}", C.WHITE) +
                        color(f"  {elapsed:.1f}s", C.DIM),
                        end="", flush=True,
                    )
            if _stop_flag.is_set():
                ex.shutdown(wait=False, cancel_futures=True)
        print()
        return results
    finally:
        _scanning.clear()
