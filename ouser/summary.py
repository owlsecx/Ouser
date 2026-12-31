from __future__ import annotations

from typing import Dict, List

from .colours import C, color
from .confidence import confidence_card
from .ui import nfo, print_header, row, section

def _print_hit_group(title: str, rows_in: List[Dict], mark: str, mark_color: str):
    if not rows_in:
        return
    section(f"{title}  ({len(rows_in)})")
    by_cat: Dict[str, List[Dict]] = {}
    for item in rows_in:
        by_cat.setdefault(item.get("category", ""), []).append(item)
    for cat, items in sorted(by_cat.items()):
        print("  " + color("│", C.YELLOW) + "  " +
              color(f"── {cat} ──", C.YELLOW + C.BOLD))
        for item in items:
            code_str = f"[{item['http_code']}]" if item.get("http_code") else ""
            print("  " + color("│", C.YELLOW) + "  " +
                  color(mark, mark_color) +
                  color(item["name"].ljust(18), C.WHITE + C.BOLD) +
                  color(code_str.ljust(7), C.CYAN) +
                  color(item["url"], C.DIM))
            if item.get("reason") and item["status"] == "WEAK":
                print("  " + color("│", C.YELLOW) + " " * 27 + color(item["reason"], C.DIM))


def print_card(username: str, results: List[Dict]) -> Dict:
    card = confidence_card(username, results)
    section(f"Scan confidence  {card['grade']}  {card['score']}/100")
    row("Confirmed", card["counts"]["CONFIRMED"], val_color=C.GREEN)
    row("Unverified", card["counts"]["WEAK"], val_color=C.YELLOW)
    row("Absent", card["counts"]["NOT FOUND"], val_color=C.DIM)
    row("Blocked", card["counts"]["BLOCKED"], val_color=C.ORANGE)
    failed = card["counts"]["ERROR"] + card["counts"]["TIMEOUT"]
    row("No answer", failed, val_color=C.RED if failed else C.DIM)
    for note in card["notes"]:
        nfo(note)
    return card


def print_summary(username: str, results: List[Dict], elapsed: float):
    confirmed = [r for r in results if r["status"] == "CONFIRMED"]
    weak = [r for r in results if r["status"] == "WEAK"]
    absent = [r for r in results if r["status"] == "NOT FOUND"]
    errors = [r for r in results if r["status"] in ("ERROR", "TIMEOUT", "BLOCKED")]

    print_header(f"Scan Summary — @{username}")

    section("Statistics")
    row("Username",   username,        val_color=C.MAGENTA)
    row("Platforms",  len(results),    val_color=C.CYAN)
    row("Confirmed",  len(confirmed),  val_color=C.GREEN if confirmed else C.DIM)
    row("Unverified", len(weak),       val_color=C.YELLOW if weak else C.DIM)
    row("Not found",  len(absent),     val_color=C.DIM)
    row("Problems",   len(errors),     val_color=C.RED if errors else C.DIM)
    row("Duration",   f"{elapsed:.2f}s", val_color=C.YELLOW)

    _print_hit_group("Confirmed", confirmed, "  ✔  ", C.GREEN)
    _print_hit_group("Unverified", weak, "  ~  ", C.YELLOW)

    if errors:
        section(f"Blocked / Errors  ({len(errors)})")
        for item in errors:
            print("  " + color("│", C.YELLOW) + "  " +
                  color(item["status"].ljust(10), C.ORANGE) + "  " +
                  color(item["name"], C.DIM))
    print_card(username, results)
