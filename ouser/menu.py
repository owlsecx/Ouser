from __future__ import annotations

import sys

from .banner import banner
from .clock import now_str
from .colours import C, color
from .help_text import show_help
from .interactive import module_batch_scan, module_card, module_export, module_last_results, module_single_scan, module_sites
from .screen import clear
from .ui import err, pause

def main_menu():
    while True:
        clear()
        banner()

        print(color("  " + now_str(), C.DIM))
        print()

        items = [
            ("1", "Single Scan      ",
             "Check one username on the saved site list", C.GREEN),
            ("2", "Batch Scan       ",
             "Up to 100 usernames from a file",         C.GREEN),
            ("3", "Last Results     ",
             "View results from last scan",             C.CYAN),
            ("4", "Export Results   ",
             "Save last results: JSON, TXT, HTML",         C.CYAN),
            ("5", "Confidence Card  ",
             "Evidence quality of the last scan",       C.YELLOW),
            ("6", "Site List        ",
             "Show the sites, or use your own list",    C.YELLOW),
        ]
        for num, name, desc, clr in items:
            print("  " + color(f"[{num}]", clr) + "  " +
                  color(name, C.WHITE) + " " +
                  color("─ " + desc, C.DIM))

        print()
        print(color("  [H]", C.YELLOW) + color("  Help              ", C.WHITE) +
              color("─ Usage, detection method, ethics", C.DIM))
        print(color("  [0]", C.RED)    + color("  Exit", C.WHITE))
        print()
        print(color("─" * 62, C.CYAN))

        choice = input(color("\n  [»] Select option: ", C.YELLOW)).strip().upper()

        if choice == "0":
            print(color("\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN))
            sys.exit(0)
        elif choice == "H":
            clear(); banner(); show_help(); pause()
        elif choice == "1":
            module_single_scan(); pause()
        elif choice == "2":
            module_batch_scan();  pause()
        elif choice == "3":
            module_last_results(); pause()
        elif choice == "4":
            module_export();      pause()
        elif choice == "5":
            module_card();        pause()
        elif choice == "6":
            module_sites();       pause()
        else:
            err("Invalid option. Type H for help.")
            pause()
