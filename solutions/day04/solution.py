"""Advent of Code 2026 - Day 4: https://adventofcode.com/2026/day/4"""
from itertools import product
from pathlib import Path

from aoc import lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


def __is_sequence_valid(sequence: str, barcode: str) -> bool:
    for i, c in enumerate(barcode):
        if c != "?" and sequence[i] != c:
            return False
    return True


# Slow, brute force approach to find the minimum number of
# instructions needed to match the barcode pattern
# Works for small barcodes with few distinct colours (part 1)
def __find_minimum_instructions(barcode: str) -> int:
    char_set = set(barcode)

    # all illegible colours '????'
    # all legible same colour 'bbb'
    if len(char_set) == 1:
        return 1

    # only 1 legible colour '??b?b?'
    if len(char_set) == 2 and '?' in char_set:
        return 1

    if '?' in char_set:
        char_set.remove('?')

    for combo_length in range(len(char_set), len(barcode) + 1):
        combos = product(''.join(map(str, char_set)), repeat=combo_length)
        for combo in combos:
            combo_str = ''.join(combo)
            sequence = (combo_str * len(barcode))[:len(barcode)]
            if __is_sequence_valid(sequence, barcode):
                return len(combo_str)

    raise ValueError("No minimum instructions found!")


def part1(text: str):
    data = parse(text)
    total_instructions = 0

    for barcode in data:
        total_instructions += __find_minimum_instructions(barcode)

    return total_instructions


# Efficient solution (can also be used for part 1)
# Find the smallest period of the barcode that is
# consistent with the known colours (part 2)
def part2(text: str):
    data = parse(text)
    barcode = "".join(data)
    for p in range(1, len(barcode) + 1):
        colour_at: list = [None] * p
        period_found = True
        for i, c in enumerate(barcode):
            if c == "?":
                continue
            r = i % p
            if colour_at[r] is None:
                colour_at[r] = c
            elif colour_at[r] != c:
                period_found = False
                break
        if period_found:
            return p

    raise ValueError("No valid period found!")


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
