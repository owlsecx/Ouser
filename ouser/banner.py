from __future__ import annotations

from .colours import C, color
from .constants import VERSION

# ─── BANNER ──────────────────────────────────────────────────
def banner():
    print(color(r"""
  ██████╗ ██╗   ██╗███████╗███████╗██████╗
 ██╔═══██╗██║   ██║██╔════╝██╔════╝██╔══██╗
 ██║   ██║██║   ██║███████╗█████╗  ██████╔╝
 ██║   ██║██║   ██║╚════██║██╔══╝  ██╔══██╗
 ╚██████╔╝╚██████╔╝███████║███████╗██║  ██║
  ╚═════╝  ╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝
""", C.CYAN))
    print(color(f"        Public Username Check  {VERSION}", C.MAGENTA))
    print(color("   Cross-checked hits · Confidence card · Private export", C.WHITE))
    print()
    print(color("  Developer : ", C.DIM + C.WHITE) + color("khaled.s.haddad", C.CYAN) +
          color("   |   Website : ", C.DIM + C.WHITE) + color("owlsec.org", C.CYAN))
    print(color("─" * 62, C.CYAN))
    print()
