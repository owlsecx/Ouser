from __future__ import annotations

import re

VERSION = "2.0.0"
MAX_BATCH = 100
_USER_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
