from __future__ import annotations

from .colours import C, color

# ─── HELP ────────────────────────────────────────────────────
def show_help():
    print()
    print(color("╔" + "═" * 60 + "╗", C.CYAN))
    print(color("║", C.CYAN) +
          color("           Ouser — Help & Usage                       ", C.BOLD + C.WHITE) +
          color("║", C.CYAN))
    print(color("╠" + "═" * 60 + "╣", C.CYAN))
    sections = [
        ("DESCRIPTION", [
            "Ouser checks the existing public profile pages",
            "for one username. Every hit is cross-checked: the",
            "same site is asked for a name that nobody has.",
        ]),
        ("MAIN MENU", [
            "[1]  Single Scan     — Scan one username",
            "[2]  Batch Scan      — Up to 100 names from a file",
            "[3]  Last Results    — View last scan results",
            "[4]  Export Results  — Save last results",
            "[5]  Confidence Card — Evidence quality of last scan",
            "[6]  Site List       — Show sites, or use your own",
            "[H]  Help            — This help page",
            "[0]  Exit",
        ]),
        ("DETECTION METHOD", [
            "404, or a page without the name, is not a hit.",
            "403, 429, and 500 are blocked, not a profile.",
            "Confirmed: the site refuses the invented name, or",
            "only the real page has the username in its title.",
            "Unverified: the same answer for both names.",
        ]),
        ("OUTPUT", [
            "Live results printed during scan",
            "Confidence card at the end of a scan",
            "Export to JSON, TXT and HTML",
            "An interrupted batch can go on later",
            "Terminal use: Ouser --help",
            "Private folder ~/.local/share/ouser/reports",
        ]),
        ("ETHICAL USE", [
            "For OSINT research and authorized use ONLY.",
            "Do NOT use for stalking or harassment.",
            "User is solely responsible for all usage.",
        ]),
    ]
    for title, lines in sections:
        header_line = "  ┌─ " + title
        padding = 60 - len(header_line)
        print(color("║", C.CYAN) +
              color(header_line, C.YELLOW) +
              " " * max(padding, 0) +
              color("║", C.CYAN))
        for line in lines:
            padded = "  │  " + line
            pad = 60 - len(padded)
            print(color("║", C.CYAN) +
                  color(padded, C.WHITE) +
                  " " * max(pad, 0) +
                  color("║", C.CYAN))
        print(color("║", C.CYAN) + " " * 60 + color("║", C.CYAN))
    print(color("╚" + "═" * 60 + "╝", C.CYAN))
    print()
