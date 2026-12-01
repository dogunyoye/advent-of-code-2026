"""Run solutions: python run.py 3   |   python run.py all"""

from __future__ import annotations

import importlib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_day(day: int) -> None:
    folder = ROOT / "solutions" / f"day{day:02d}"
    input_file = folder / "input.txt"
    if not input_file.exists():
        print(f"Day {day:02d}: no input.txt")
        return
    module = importlib.import_module(f"solutions.day{day:02d}.solution")
    text = input_file.read_text()
    print(f"Day {day:02d}")
    for part in ("part1", "part2"):
        start = time.perf_counter()
        answer = getattr(module, part)(text)
        elapsed = (time.perf_counter() - start) * 1000
        print(f"  {part}: {answer}  ({elapsed:.1f} ms)")


def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    if arg == "all":
        days = sorted(int(p.name[3:]) for p in (ROOT / "solutions").glob("day[0-9][0-9]"))
    else:
        days = [int(arg)]
    for day in days:
        run_day(day)


if __name__ == "__main__":
    main()
