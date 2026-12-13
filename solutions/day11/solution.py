"""Advent of Code 2026 - Day 11: https://adventofcode.com/2026/day/11"""

import ast
from pathlib import Path

from aoc import ints, lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


def _run_logistics_software(program: list[str], number: int) -> int:
    acc = number
    for instruction in program:
        expr = instruction[6:]
        if 'if' in expr:
            expr += ' else acc'
        tree = ast.parse(expr, mode="eval")
        code = compile(tree, filename="<expr>", mode="eval")
        env = {"acc": acc}
        acc = eval(code, {"__builtins__": {}}, env)
    return acc


def _clip(
    start: int, end: int, gt_or_lt: str, condition_num: int, holds: bool
) -> tuple[int, int] | None:
    """The part of [start, end] where `acc <gt_or_lt> condition_num` is `holds`, or None."""
    if gt_or_lt == "<":
        if holds:
            end = min(end, condition_num - 1)       # acc < condition_num
        else:
            start = max(start, condition_num)       # acc >= condition_num
    else:
        if holds:
            start = max(start, condition_num + 1)   # acc > condition_num
        else:
            end = min(end, condition_num)           # acc <= condition_num
    return (start, end) if start <= end else None


def _merge(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Sort the ranges and join any that overlap or touch."""
    merged = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _find_ranges(program: list[str], number: int) -> list[tuple[int, int]]:
    """Work backwards from `number` to every range of starting values that ends at it."""
    ranges = [(number, number)]
    for instruction in reversed(program):
        parts = instruction.split(" ")
        new_ranges = []
        for start, end in ranges:
            # 1. the values before this line, if the line ran
            if "- acc" in instruction:          # acc = num - acc  (a mirror, so the ends swap)
                num = int(parts[2])
                ran = (num - end, num - start)
            else:                               # acc = acc + num
                num = int(parts[4])
                ran = (start - num, end - num)

            if "if" not in instruction:
                new_ranges.append(ran)
                continue

            gt_or_lt = parts[7]
            condition_num = int(parts[8])
            # 2. "ran" only counts where the condition was true before the line
            ran = _clip(*ran, gt_or_lt, condition_num, holds=True)
            # 3. "didn't run" only counts where the condition was false
            stayed = _clip(start, end, gt_or_lt, condition_num, holds=False)
            new_ranges += [r for r in (ran, stayed) if r is not None]

        ranges = _merge(new_ranges)
    return ranges


def part1(text: str):
    data = parse(text)
    return _run_logistics_software(data, 2026)


def part2(text: str):
    data = parse(text)
    ranges = _find_ranges(data, 2026)
    return sum(end - start + 1 for start, end in ranges)


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
