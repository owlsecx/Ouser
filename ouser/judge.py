from __future__ import annotations

from typing import Optional

from .constants import _STATUS_MARKERS

def judge_profile(
    username: str,
    status_code: Optional[int],
    body: str,
    final_url: str,
    error_str: str,
) -> str:
    if status_code is None:
        return "ERROR"
    code = int(status_code)
    if code == 404:
        return "NOT FOUND"
    if code in (401, 403, 429) or code >= 500:
        return "BLOCKED"
    if code != 200:
        return "NOT FOUND"
    user = username.lower()
    final = (final_url or "").lower()
    text = (body or "")[:262144].lower()
    if user not in final and user not in text:
        return "NOT FOUND"
    marker = (error_str or "").strip().lower()
    if marker in _STATUS_MARKERS:
        return "WEAK"
    if marker and marker in text:
        return "NOT FOUND"
    return "CONFIRMED"
