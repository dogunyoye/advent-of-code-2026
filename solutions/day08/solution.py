"""Advent of Code 2026 - Day 8: https://adventofcode.com/2026/day/8"""

from math import isqrt
from pathlib import Path

from aoc import ints, lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


def part1(text: str) -> str:
    data = parse(text)
    seed = list(data[0].split(" ")[1])
    start_idx = int(data[1].split(": ")[1])
    password_length = int(data[2].split(": ")[1])

    steps, l = 0, 1
    while len(seed) < start_idx + password_length:
        seed.extend(seed[steps:steps + l][::-1])
        steps += 1
        l += 1

    return "".join(seed[start_idx - 1:start_idx + password_length - 1])


def _char_at(seed: list[str], i: int) -> str:
    """Return the character at 0-based position i without building the string.

    Step k appends block k = reverse(S[k..2k]), which has k + 1 characters and
    starts at position len(seed) + k(k+1)/2. Every appended character is a copy
    of an earlier one, so trace i back until it lands inside the seed.
    """
    n = len(seed)
    while i >= n:
        j = i - n                         # how far past the seed i is
        k = (isqrt(8 * j + 1) - 1) // 2   # largest k with k(k+1)/2 <= j
        offset = j - k * (k + 1) // 2     # position inside block k
        i = 2 * k - offset                # block k is S[2k], S[2k-1], ..., S[k]
    return seed[i]


def part2(text: str) -> str:
    data = parse(text)
    seed = list(data[0].split(" ")[1])
    start_idx = 100_000_000_000_000 + int(data[1].split(": ")[1])
    password_length = int(data[2].split(": ")[1])

    # start_idx counts from 1, _char_at counts from 0
    return "".join(
        _char_at(seed, start_idx - 1 + t) for t in range(password_length)
    )


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
