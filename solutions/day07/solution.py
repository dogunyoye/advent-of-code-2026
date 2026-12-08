"""Advent of Code 2026 - Day 7: https://adventofcode.com/2026/day/7"""

from pathlib import Path

from aoc import lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


def _find_shovel_position(instructions: dict[str, str], location: str, positions: dict) -> dict[str, tuple]:
    positions = dict(positions)
    instruction  = instructions[location]
    parts = instruction.split()

    if "is between" in instruction:
        first = parts[3]
        second = parts[5]
        if first not in positions:
            positions = _find_shovel_position(instructions, first, positions)
        if second not in positions:
            positions = _find_shovel_position(instructions, second, positions)

        positions[location] = (
            (positions[first][0] + positions[second][0]) // 2,
            (positions[first][1] + positions[second][1]) // 2,
        )
    elif "from" in instruction:
        root = parts[4]
        if root not in positions:
            positions = _find_shovel_position(instructions, root, positions)

        offsets = parts[2].split(",")
        dx, dy = int(offsets[0]), int(offsets[1])
        positions[location] = (positions[root][0] + dx, positions[root][1] + dy)
    elif "is at" in instruction:
        coordinates = parts[3].split(",")
        positions[parts[0]] = (int(coordinates[0]), int(coordinates[1]))

    return positions


def part1(text: str):
    data = parse(text)
    instruction_map = {}
    for instruction in data:
        parts = instruction.split()
        instruction_map[parts[0]] = instruction

    positions = _find_shovel_position(instruction_map, "SHOVEL", {})
    return positions["SHOVEL"]


def part2(text: str):
    data = parse(text)
    return None


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
