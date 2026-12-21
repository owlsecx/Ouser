from __future__ import annotations

import os
from pathlib import Path

def tool_home() -> Path:
    base = os.environ.get("OUSER_HOME")
    if not base:
        xdg = os.environ.get("XDG_DATA_HOME")
        if xdg:
            base = str(Path(xdg) / "ouser")
        else:
            base = str(Path.home() / ".local" / "share" / "ouser")
    return Path(base)


def default_report_dir() -> str:
    return str(tool_home() / "reports")


def _prepare_dir(path: str) -> str:
    folder = Path(os.path.expanduser(path or default_report_dir()))
    folder.mkdir(parents=True, exist_ok=True)
    home = tool_home()
    try:
        if folder == home or home in folder.parents:
            current = folder
            while True:
                os.chmod(current, 0o700)
                if current == home:
                    break
                current = current.parent
    except OSError:
        pass
    return str(folder)


def _write_private(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.chmod(path, 0o600)
