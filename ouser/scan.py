from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List

from .clock import now_short
from .colours import C, color
from .constants import VERSION
from .deps import requests
from .judge import judge_profile
from .paths import default_report_dir
from .sites import get_sites

HEADERS = {
    "User-Agent": f"Ouser/{VERSION} owlsec.org",
}

_stop_flag = threading.Event()
_scanning = threading.Event()
_print_lock = threading.Lock()
_output_dir: str = default_report_dir()

def safe_print(msg: str):
    with _print_lock:
        print(msg)

def check_site(
    category: str,
    name: str,
    url: str,
    error_str: str,
    username: str,
    timeout: int = 7,
) -> Dict:
    if _stop_flag.is_set():
        return {"name": name, "category": category, "url": url,
                "status": "SKIPPED", "http_code": None, "ts": now_short()}
    if requests is None:
        return {"name": name, "category": category, "url": url,
                "status": "ERROR", "http_code": None, "ts": now_short()}
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=(3.05, timeout),
            allow_redirects=True,
            verify=True,
            proxies={"http": None, "https": None},
        )
        status = judge_profile(
            username, response.status_code, response.text,
            response.url, error_str,
        )
        return {
            "name":     name,
            "category": category,
            "url":      response.url or url,
            "status":   status,
            "http_code": response.status_code,
            "ts":       now_short(),
        }
    except requests.exceptions.Timeout:
        return {"name": name, "category": category, "url": url,
                "status": "TIMEOUT", "http_code": None, "ts": now_short()}
    except Exception:
        return {"name": name, "category": category, "url": url,
                "status": "ERROR", "http_code": None, "ts": now_short()}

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
        sites = get_sites(username)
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
                ex.submit(check_site, cat, name, url, err_s, username): (cat, name)
                for cat, name, url, err_s in sites
            }
            for fut in as_completed(future_map):
                if _stop_flag.is_set():
                    break
                try:
                    res = fut.result()
                except Exception:
                    res = {"name": "?", "category": "?", "url": "?",
                           "status": "ERROR", "http_code": None, "ts": now_short()}
                results.append(res)
                done[0] += 1
                print_result(res)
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
