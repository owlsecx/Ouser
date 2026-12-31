from __future__ import annotations

import html
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from . import scan as scan
from .clock import now_str
from .confidence import confidence_card
from .constants import VERSION
from .htmlkit import html_chip, html_page, html_search, html_table, html_tiles
from .paths import _prepare_dir, _write_private
from .ui import ok

def results_to_html(username: str, results: List[Dict], card: Dict, elapsed: float) -> str:
    counts = card["counts"]
    body = html_tiles([
        ("Confirmed", counts["CONFIRMED"], "pages of this name"),
        ("Unverified", counts["WEAK"], "site cannot tell"),
        ("Not found", counts["NOT FOUND"], ""),
        ("No answer", counts["BLOCKED"] + counts["ERROR"] + counts["TIMEOUT"], "blocked or failed"),
        ("Evidence", f"{card['grade']}", f"{card['score']}/100")])
    kinds = {"CONFIRMED": "good", "WEAK": "low", "BLOCKED": "medium", "ERROR": "high", "TIMEOUT": "medium"}
    order = ["CONFIRMED", "WEAK", "BLOCKED", "TIMEOUT", "ERROR", "NOT FOUND", "SKIPPED"]
    rows = []
    for r in sorted(results, key=lambda r: (order.index(r["status"]), r["category"], r["name"])):
        link = html.escape(r["url"], quote=True)
        rows.append([r["name"], r["category"],
                     (html_chip("unverified" if r["status"] == "WEAK" else r["status"].lower(), kinds.get(r["status"], "info")), "n"),
                     str(r.get("http_code") or ""),
                     (f'<a href="{link}" rel="noreferrer">{link}</a>' if r["status"] in ("CONFIRMED", "WEAK") else link, "b"),
                     r.get("reason", "")])
    body += "<h2>Sites</h2>" + html_search("Filter…") + html_table(
        ["Site", "Kind", "Result", "HTTP", "Address", "Reason"], rows, find=True)
    return html_page("Ouser", VERSION, "khaled.s.haddad · owlsec.org", f"@{username}",
                     [("Checked", now_str()), ("Duration", f"{elapsed:.1f} s")], body,
                     "a page with this name is not proof of the same person")


def export_results(username: str, results: List[Dict], elapsed: float):
    outdir = Path(_prepare_dir(scan._output_dir))
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", username)[:32] or "user"
    confirmed = [r for r in results if r["status"] == "CONFIRMED"]
    weak = [r for r in results if r["status"] == "WEAK"]
    card = confidence_card(username, results)

    json_path = outdir / f"{safe}_{ts}.json"
    payload = {
        "meta": {
            "tool":       f"Ouser {VERSION}",
            "developer":  "khaled.s.haddad",
            "website":    "owlsec.org",
            "username":   username,
            "scanned_at": now_str(),
            "elapsed_s":  round(elapsed, 2),
            "total":      len(results),
            "confirmed":  len(confirmed),
            "unverified": len(weak),
            "grade":      card["grade"],
            "score":      card["score"],
        },
        "notes": card["notes"],
        "results": results,
    }
    _write_private(json_path, json.dumps(payload, indent=2, ensure_ascii=False))
    ok(f"JSON  →  {json_path}")

    txt_path = outdir / f"{safe}_{ts}.txt"
    lines = [
        f"# Ouser {VERSION} — owlsec.org",
        f"# Username : {username}",
        f"# Scanned  : {now_str()}",
        f"# Grade    : {card['grade']}  {card['score']}/100",
        f"# Confirmed: {len(confirmed)}   Unverified: {len(weak)}",
        "",
    ]
    for note in card["notes"]:
        lines.append(f"# {note}")
    if card["notes"]:
        lines.append("")
    for item in confirmed + weak:
        lines.append(
            f"[{item['status']:9}] [{item['category']:10}] "
            f"{item['name']:20} {item['url']}"
        )
    _write_private(txt_path, "\n".join(lines))
    ok(f"TXT   →  {txt_path}")

    html_path = outdir / f"{safe}_{ts}.html"
    _write_private(html_path, results_to_html(username, results, card, elapsed))
    ok(f"HTML  →  {html_path}")
