from __future__ import annotations

from typing import Dict, List

_last_username: str        = ""
_last_results:  List[Dict] = []
_last_elapsed:  float      = 0.0
def _remember(username: str, results: List[Dict], elapsed: float) -> None:
    global _last_username, _last_results, _last_elapsed
    _last_username = username
    _last_results = results
    _last_elapsed = elapsed
