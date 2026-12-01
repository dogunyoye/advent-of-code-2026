"""Advent of Code 2026 - Day 1: https://adventofcode.com/2026/day/1"""
import math
from collections import Counter
from pathlib import Path

from aoc import ints, lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str) -> list[int]:
    return [int(line.strip()) for line in lines(text) if line.strip()]


def part1(text: str) -> int:
    ids = parse(text)
    return math.prod(container_id for container_id, _ in Counter(ids).most_common(3))


def part2(text: str) -> int:
    ids = parse(text)
    least_common = [container_id for container_id, _ in Counter(ids).most_common()]
    least_common.reverse()
    return math.prod(container_id for container_id in least_common[:3])


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
