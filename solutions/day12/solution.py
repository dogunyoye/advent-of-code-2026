"""Advent of Code 2026 - Day 12: https://adventofcode.com/2026/day/12"""

import itertools
import re
from collections import deque
from pathlib import Path

from aoc import lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


def _build_recursive_and_mundane_maps(data: list[str]) -> tuple[dict, dict]:
    recursive_map = {}
    mundane_map = {}

    match = re.search(r'Room\s+"([^"]*)"', data[0])
    room_name = match.group(1)
    current_map = []

    for i in range(1, len(data)):
        line = data[i]

        if line == '':
            continue

        if "Room" in line:
            mundane_map[room_name] = list(current_map)
            match = re.search(r'Room\s+"([^"]*)"', line)
            room_name = match.group(1)
            current_map = []
            continue

        if '#' in line and '' == data[i - 1]:
            recursive_map[room_name] = list(current_map)
            current_map = []

        grid_row = []
        for c in line:
            grid_row.append(c)
        current_map.append(grid_row)

    mundane_map[room_name] = list(current_map)
    return recursive_map, mundane_map


def _print_grid(grid: list[list[str]]):
    for row_list in grid:
        print("".join(row_list))
    print()


def _convert(room_map: list[list[str]]) -> dict:
    grid = {}
    for i, row in enumerate(room_map):
        for j, c in enumerate(row):
            grid[(i, j)] = c
    return grid


def _build_map(grid: list[list[str]]) -> dict:
    result = {}
    for row, row_list in enumerate(grid):
        for col, c in enumerate(row_list):
            result[(row, col)] = c
    return result


def _build_grid(recursive_map: list, recursive_or_mundane_map: dict) -> list:
    mundane_grid = []
    for row in recursive_map:
        grid_row = []
        for c in row:
            grid_row.append(recursive_or_mundane_map[c])
        zipped = list(zip(*grid_row))
        for i, _ in enumerate(list(zip(*grid_row))):
            mundane_grid.append(list(itertools.chain.from_iterable(zipped[i])))

    # _print_grid(mundane_grid)
    return mundane_grid


def _find_starts_and_ends(room_map: dict) -> tuple[set, set]:
    starts = set()
    ends = set()
    max_col = max(col for _, col in room_map)

    for k, v in room_map.items():
        if k[1] == 0 and v == '.':
            starts.add(k)
        elif k[1] == max_col and v == '.':
            ends.add(k)
    return starts, ends


def _find_open_border_points(room_map: list[list[str]]) -> dict[str, tuple[int, int]]:
    """The room's doors: the open '.' cell on each side of its outer wall, keyed N/E/S/W."""
    last = len(room_map) - 1
    doors = {}

    for row, row_list in enumerate(room_map):
        for col, c in enumerate(row_list):
            if c != '.':
                continue
            if row == 0:
                doors["N"] = (row, col)
            elif row == last:
                doors["S"] = (row, col)
            elif col == 0:
                doors["W"] = (row, col)
            elif col == last:
                doors["E"] = (row, col)

    return doors


def _bfs_distances(grid: dict, start: tuple[int, int]) -> dict[tuple[int, int], int]:
    """Steps from `start` to every '.' cell it can reach."""
    distances = {start: 0}
    queue = deque([start])

    while queue:
        row, col = queue.popleft()
        for neighbor in [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]:
            if grid.get(neighbor) == '.' and neighbor not in distances:
                distances[neighbor] = distances[(row, col)] + 1
                queue.append(neighbor)

    return distances


def _build_door_distance_map(
    door_map: dict[str, tuple[int, int]], room_map: list[list[str]]
) -> dict[str, dict[str, int]]:
    """Distances between each pair of the room's doors, keyed by side: map["W"]["E"].

    A pair of doors with no path between them is left out, so "no entry" means "no way through".
    """
    grid = _convert(room_map)
    distance_map = {}
    for door, start in door_map.items():
        # one BFS per door reaches every other door at once
        reachable = _bfs_distances(grid, start)
        distance_map[door] = {
            other_door: reachable[end]
            for other_door, end in door_map.items()
            if other_door != door and end in reachable
        }
    return distance_map


def _bfs(grid: dict, starts: set, ends: set) -> int:
    queue = list(starts)
    visited = set(starts)
    steps = 0

    while queue:
        next_queue = []
        for node in queue:
            if node in ends:
                return steps
            row, col = node
            neighbors = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]
            for neighbor in neighbors:
                if neighbor in grid and grid[neighbor] == '.' and neighbor not in visited:
                    visited.add(neighbor)
                    next_queue.append(neighbor)
        queue = next_queue
        steps += 1

    return -1


def _recursive_expand(room_map: list, recursive_map: dict, expansions: int) -> list:
    if expansions == 0:
        return room_map

    expanded_grid = _build_grid(room_map, recursive_map)
    return _recursive_expand(expanded_grid, recursive_map, expansions - 1)


def part1(text: str):
    data = parse(text)
    recursive_map, mundane_map = _build_recursive_and_mundane_maps(data)
    grid = _build_grid(recursive_map['T'], mundane_map)
    # grid_dict = _convert(grid)
    # starts, ends = _find_starts_and_ends(grid_dict)
    expanded_grid = _recursive_expand(recursive_map['T'], recursive_map, 8)
    expanded_grid_dict = _build_map(expanded_grid)
    starts, ends = _find_starts_and_ends(expanded_grid_dict)
    return _bfs(expanded_grid_dict, starts, ends)


def part2(text: str):
    data = parse(text)
    return None


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
