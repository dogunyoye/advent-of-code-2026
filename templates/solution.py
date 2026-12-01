"""Advent of Code 2026 - Day {day}: https://adventofcode.com/2026/day/{day}"""

from pathlib import Path

from aoc import ints, lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


def part1(text: str):
    data = parse(text)
    return None


def part2(text: str):
    data = parse(text)
    return None


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
