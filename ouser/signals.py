from __future__ import annotations

import sys

from .colours import C, color
from .scan import _scanning, _stop_flag

def _on_sigint(_signum, _frame):
    _stop_flag.set()
    if not _scanning.is_set():
        print(color("\n\n  [!] Interrupted — owlsec.org\n", C.YELLOW))
        sys.exit(130)
