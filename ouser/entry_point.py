from __future__ import annotations

import signal
import sys

from .cli import main as _cli_main
from .colours import C, color
from .signals import _on_sigint


def main() -> None:
    signal.signal(signal.SIGINT, _on_sigint)
    try:
        sys.exit(_cli_main())
    except KeyboardInterrupt:
        print(color("\n\n  [✔] Terminated — owlsec.org\n", C.YELLOW))
    except EOFError:
        print(color("\n\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN))
    except Exception as exc:
        print(color(f"\n  [✘] Fatal error: {exc}", C.RED))
        sys.exit(1)
