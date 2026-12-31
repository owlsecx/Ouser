from __future__ import annotations

import html
import re
from typing import NamedTuple, Optional, Tuple


class Answer(NamedTuple):
    """What a site says about one name."""
    code:  Optional[int]
    url:   str
    text:  str

    @property
    def title(self) -> str:
        found = re.search(r"(?is)<title[^>]*>(.*?)</title>", self.text)
        return re.sub(r"\s+", " ", html.unescape(found.group(1))).strip() if found else ""


def _contains(name: str, text: str) -> bool:
    """The whole name, not a part of a longer word."""
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", text or "", re.IGNORECASE) is not None


def judge_profile(username: str, answer: Answer, missing: str) -> str:
    """ERROR, BLOCKED, NOT FOUND or CLAIMED (it looks like a page of this user)."""
    if answer.code is None:
        return "ERROR"
    if answer.code in (400, 404, 410):
        return "NOT FOUND"
    if answer.code != 200:
        return "BLOCKED"
    if not _contains(username, answer.url) and not _contains(username, answer.text):
        return "NOT FOUND"
    marker, text = missing.strip().lower(), answer.text.lower()
    if marker.startswith("+"):
        return "CLAIMED" if marker[1:] in text else "NOT FOUND"
    if marker and marker in text:
        return "NOT FOUND"
    return "CLAIMED"


def cross_check(username: str, answer: Answer, other: Answer, other_name: str, missing: str) -> Tuple[str, str]:
    """(CONFIRMED or WEAK, reason). The site was also asked for a name that
    nobody has: many sites answer 200 for every name."""
    verdict = judge_profile(other_name, other, missing)
    if verdict == "NOT FOUND":
        return "CONFIRMED", "the site refuses a name that nobody has"
    if verdict != "CLAIMED":
        return "WEAK", "the site did not answer the cross-check"
    if answer.title != other.title and _contains(username, answer.title):
        return "CONFIRMED", "the title of the page names this user"
    return "WEAK", "the site answers the same for a name that nobody has"
