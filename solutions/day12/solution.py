"""Advent of Code 2026 - Day 12: https://adventofcode.com/2026/day/12"""

import heapq
import re
from collections import deque
from pathlib import Path

from aoc import lines

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


ROOM_RE = re.compile(r'Room\s+"([^"]*)"')


def _room_name(line: str) -> str:
    match = ROOM_RE.search(line)
    if match is None:
        raise ValueError(f"No room name in line: {line!r}")
    return match.group(1)


def _build_recursive_and_mundane_maps(data: list[str]) -> tuple[dict, dict]:
    recursive_map = {}
    mundane_map = {}

    room_name = _room_name(data[0])
    current_map = []

    for i in range(1, len(data)):
        line = data[i]

        if line == '':
            continue

        if "Room" in line:
            mundane_map[room_name] = list(current_map)
            room_name = _room_name(line)
            current_map = []
            continue

        if '#' in line and '' == data[i - 1]:
            recursive_map[room_name] = list(current_map)
            current_map = []

        current_map.append(list(line))

    mundane_map[room_name] = list(current_map)
    return recursive_map, mundane_map


def _convert(room_map: list[list[str]]) -> dict:
    grid = {}
    for i, row in enumerate(room_map):
        for j, c in enumerate(row):
            grid[(i, j)] = c
    return grid


def _find_doors(room_map: list[list[str]]) -> dict[str, tuple[int, int]]:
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


Node = tuple[int, int, str]                     # (tile row, tile col, door)
Tables = dict[str, dict[str, dict[str, int]]]   # room -> door -> other door -> distance

# stepping out through a door lands on the facing door of the neighbouring tile
STEP_THROUGH = {"N": (-1, 0, "S"), "S": (1, 0, "N"), "E": (0, 1, "W"), "W": (0, -1, "E")}


def _dijkstra(letter_grid: list[list[str]], tables: Tables, start: Node) -> dict[Node, int]:
    """Shortest distance from `start` to every reachable door of every tile in `letter_grid`.

    Each tile is a room whose door-to-door distances come from `tables`;
    stepping from one tile's door into the neighbouring tile costs 1.
    """
    size = len(letter_grid)
    dist = {start: 0}
    heap = [(0, start)]

    while heap:
        d, node = heapq.heappop(heap)
        if d > dist[node]:      # a cheaper copy of this node was already handled
            continue
        row, col, door = node

        # across the tile, to one of its other doors
        edges = [
            ((row, col, other), cost)
            for other, cost in tables[letter_grid[row][col]].get(door, {}).items()
        ]
        # out through this door into the neighbouring tile
        dr, dc, facing = STEP_THROUGH[door]
        if 0 <= row + dr < size and 0 <= col + dc < size:
            edges.append(((row + dr, col + dc, facing), 1))

        for neighbor, cost in edges:
            if d + cost < dist.get(neighbor, float("inf")):
                dist[neighbor] = d + cost
                heapq.heappush(heap, (d + cost, neighbor))

    return dist


def _level_up(recursive_map: dict[str, list[list[str]]], tables: Tables) -> Tables:
    """Every room's door table one level up, built from its grid of level-below tiles."""
    new_tables = {}
    for room_name, letter_grid in recursive_map.items():
        last = len(letter_grid) - 1
        mid = len(letter_grid) // 2
        # the room's own doors are the outward-facing doors of its edge-middle tiles
        outer = {
            "N": (0, mid, "N"),
            "S": (last, mid, "S"),
            "W": (mid, 0, "W"),
            "E": (mid, last, "E"),
        }

        room_table = {}
        for door, start in outer.items():
            dist = _dijkstra(letter_grid, tables, start)
            room_table[door] = {
                other: dist[node]
                for other, node in outer.items()
                if other != door and node in dist
            }
        new_tables[room_name] = room_table

    return new_tables


def part1(text: str):
    data = parse(text)
    recursive_map, mundane_map = _build_recursive_and_mundane_maps(data)
    distance_map = {}

    for room_name, room_map in mundane_map.items():
        door_map = _find_doors(room_map)
        distance_map[room_name] = _build_door_distance_map(door_map, room_map)

    for _ in range(9):
        distance_map = _level_up(recursive_map, distance_map)

    return distance_map["T"]["W"]["E"]


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
