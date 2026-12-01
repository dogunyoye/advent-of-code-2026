"""Download a day's puzzle input using your Advent of Code session cookie.

Set the cookie in the AOC_SESSION environment variable (or in a .env file at the
repo root as ``AOC_SESSION=...``). Grab it from your browser's dev tools after
logging in to adventofcode.com.
"""

from __future__ import annotations

import os
import urllib.request
from pathlib import Path

YEAR = 2026
ROOT = Path(__file__).resolve().parent.parent
USER_AGENT = os.environ.get("AOC_USER_AGENT", "advent-of-code-2026 personal input fetcher (python urllib)")


def _session() -> str | None:
    if token := os.environ.get("AOC_SESSION"):
        return token.strip()
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "AOC_SESSION":
                return value.strip().strip('"').strip("'")
    return None


def fetch_input(day: int, dest: Path) -> bool:
    """Fetch the input for ``day`` into ``dest``. Returns True on success."""
    token = _session()
    if not token:
        print("No AOC_SESSION set; skipping input download.")
        return False

    req = urllib.request.Request(
        f"https://adventofcode.com/{YEAR}/day/{day}/input",
        headers={"Cookie": f"session={token}", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            dest.write_bytes(resp.read())
    except Exception as exc:  # noqa: BLE001 - report and carry on
        print(f"Could not download input for day {day}: {exc}")
        return False
    print(f"Saved input to {dest.relative_to(ROOT)}")
    return True
