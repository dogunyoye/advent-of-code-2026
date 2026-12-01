"""Scaffold a new day: python new_day.py 3  (defaults to today's date in December)."""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

from aoc.fetch import fetch_input

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"


def main() -> None:
    day = int(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today().day
    folder = ROOT / "solutions" / f"day{day:02d}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "__init__.py").touch()

    for name in ("solution.py", "test_solution.py"):
        target = folder / name
        if target.exists():
            print(f"{target.relative_to(ROOT)} already exists, leaving it alone.")
            continue
        template = (TEMPLATES / name).read_text()
        target.write_text(template.replace("{day:02d}", f"{day:02d}").replace("{day}", str(day)))
        print(f"Created {target.relative_to(ROOT)}")

    (folder / "example.txt").touch()
    input_file = folder / "input.txt"
    if not input_file.exists() or input_file.stat().st_size == 0:
        if not fetch_input(day, input_file):
            input_file.touch()


if __name__ == "__main__":
    main()
