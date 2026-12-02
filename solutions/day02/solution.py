"""Advent of Code 2026 - Day 2: https://adventofcode.com/2026/day/2"""

from pathlib import Path

from aoc import ints, lines  # noqa: F401

HERE = Path(__file__).parent
WAYPOINTS = "roygbv"

def parse(text: str):
    return lines(text)


def find_distance(idx: int, next_idx: int) -> int:
    distance = 0
    if next_idx == idx:
        distance += len(WAYPOINTS)
    elif next_idx > idx:
        distance += next_idx - idx
    elif next_idx < idx:
        distance += 5 - idx + next_idx + 1
    return distance


def part1(text: str) -> int:
    data = parse(text)
    distance, idx = 0, 0
    for instruction in data[0]:
        next_idx = WAYPOINTS.index(instruction)
        distance += find_distance(idx, next_idx)
        idx = next_idx
    return distance


def part2(text: str) -> int:
    data = parse(text)
    max_distance = 0

    for start in set(list(data[0])):
        distance = 0
        instructions = list(data[0])
        instructions.remove(start)
        current_position = start
        distance += find_distance(WAYPOINTS.index('r'), WAYPOINTS.index(start))

        while instructions:
            step_distance = 0
            to_remove = ''
            remaining = set(instructions)
            for next_instruction in remaining:
                idx = WAYPOINTS.index(current_position)
                next_idx = WAYPOINTS.index(next_instruction)
                dist = find_distance(idx, next_idx)
                if dist > step_distance:
                    step_distance = dist
                    to_remove = next_instruction
            distance += step_distance
            current_position = to_remove
            instructions.remove(to_remove)

        if distance > max_distance:
            max_distance = distance

    return max_distance


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
