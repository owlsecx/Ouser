from __future__ import annotations

from typing import Dict, List

def confidence_card(username: str, results: List[Dict]) -> Dict:
    counts = {
        "CONFIRMED": 0,
        "WEAK": 0,
        "NOT FOUND": 0,
        "BLOCKED": 0,
        "ERROR": 0,
        "TIMEOUT": 0,
        "SKIPPED": 0,
    }
    for item in results:
        status = item.get("status", "ERROR")
        counts[status] = counts.get(status, 0) + 1
    finished = len(results)
    # a site that says the same about every name is no evidence either
    bad = counts["BLOCKED"] + counts["ERROR"] + counts["TIMEOUT"] + counts["WEAK"]
    score = 0 if finished == 0 else round(100 * (finished - bad) / finished)
    if score >= 90:
        letter = "A"
    elif score >= 75:
        letter = "B"
    elif score >= 60:
        letter = "C"
    elif score >= 40:
        letter = "D"
    else:
        letter = "F"
    notes: List[str] = []
    if counts["CONFIRMED"] == 0:
        notes.append("No confirmed page for this username")
    if counts["WEAK"]:
        notes.append(f"{counts['WEAK']} site(s) answer the same for a name that nobody has")
    if counts["BLOCKED"]:
        notes.append(f"{counts['BLOCKED']} site(s) blocked the check")
    if counts["ERROR"] or counts["TIMEOUT"]:
        notes.append(f"{counts['ERROR'] + counts['TIMEOUT']} site(s) did not answer")
    if counts["CONFIRMED"]:
        notes.append(f"{counts['CONFIRMED']} page(s) still show this username")
    return {
        "username": username,
        "score": score,
        "grade": letter,
        "counts": counts,
        "notes": notes,
    }
