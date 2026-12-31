from __future__ import annotations

from .constants import _USER_RE

def clean_username(value: str) -> str:
    text = (value or "").strip()
    if text.startswith("@"):
        text = text[1:].strip()
    if any(ch in text for ch in "/\\?#%: "):
        return ""
    if _USER_RE.match(text):
        return text
    return ""
