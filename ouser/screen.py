from __future__ import annotations

import os
import sys

# ─── HELPERS ─────────────────────────────────────────────────
def clear():
    if os.environ.get("OUSER_NO_CLEAR"):
        return
    if os.name == "nt":
        os.system("cls")
        return
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()
