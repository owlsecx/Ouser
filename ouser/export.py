from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from . import scan as scan
from .clock import now_str
from .confidence import confidence_card
from .constants import VERSION
from .paths import _prepare_dir, _write_private
from .ui import ok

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
