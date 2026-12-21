"""Advent of Code 2026 - Day 6: https://adventofcode.com/2026/day/6"""
from collections import deque
from pathlib import Path

from aoc import lines

HERE = Path(__file__).parent
KNOWN_COORDINATES = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
LIGHT_ID = 2026


def parse(text: str):
    return lines(text)


def _build_grid(data: list[str]) -> dict[int, list[int]]:
    grid = {}
    for line in data:
        connections = line.split("-")
        left = int(connections[0])
        right = connections[1].split(",")
        for num in right:
            if int(num) in grid:
                grid[int(num)].append(left)
            else:
                grid[int(num)] = [left]

            if left in grid:
                grid[left].append(int(num))
            else:
                grid[left] = [int(num)]
    return grid


def _bfs(light_id: int, grid: dict[int, list[int]]) -> dict[int, int]:
    queue = deque()
    queue.append((light_id, 0))
    seen = {light_id}

    step_map = {}
    while queue:
        current_light_id, steps = queue.popleft()
        step_map[current_light_id] = steps

        for connected_light_id in grid[current_light_id]:
            if connected_light_id not in seen:
                seen.add(connected_light_id)
                queue.append((connected_light_id, steps + 1))
    return step_map


def _distance_map(
    position: tuple[int, int],
    step_map: dict[int, int],
) -> dict[int, set[tuple[int, int]]]:
    distance_map = {}
    for steps in step_map.values():
        if steps not in distance_map:
            distance_map[steps] = set()
            for dx in range(-steps, steps + 1):
                dy = steps - abs(dx)
                distance_map[steps].add((position[0] + dx, position[1] + dy))
                distance_map[steps].add((position[0] + dx, position[1] - dy))
    return distance_map


def _candidates_map(
    step_map: dict[int, int],
    distance_map: dict[int, set],
) -> dict[int, set[tuple[int, int]]]:
    candidates_map = {}
    for light_id, steps in step_map.items():
        candidates_map[light_id] = set(distance_map[steps])
    return candidates_map


def part1(text: str):
    data = parse(text)
    grid = _build_grid(data)

    while len(grid) != 1:
        to_remove = []
        for k, v in grid.items():
            if len(v) != 4:
                to_remove.append(k)

        for light_id in to_remove:
            del grid[light_id]
            for k, v in grid.items():
                if light_id in v:
                    v.remove(light_id)

    return next(iter(grid.keys()))


def part2(
    text: str,
    known_coordinates: dict[int, tuple[int, int]] = KNOWN_COORDINATES,
    light_id: int = LIGHT_ID,
) -> tuple[int, int]:
    data = parse(text)
    grid = _build_grid(data)
    known_coordinates = dict(known_coordinates)

    candidates_map = None
    for l_id, pos in known_coordinates.items():
        step_map = _bfs(l_id, grid)
        cm = _candidates_map(step_map, _distance_map(pos, step_map))
        candidates_map = cm if candidates_map is None else {
            k: candidates_map[k] & cm[k] for k in candidates_map
        }

    if candidates_map is None:
        raise ValueError("At least one known coordinate is required")

    while len(known_coordinates) != len(grid):
        new_known_coordinates = []
        for k, v in candidates_map.items():
            if not v:
                raise ValueError(f"Light {k} has no possible positions left")
            if len(v) == 1:
                known_coordinates[k] = next(iter(v))
                new_known_coordinates.append((k, known_coordinates[k]))

        if not new_known_coordinates:
            raise ValueError(
                f"Stuck: placed {len(known_coordinates)} of {len(grid)} lights, "
                "remaining lights have multiple possible positions"
            )

        for l_id, r in new_known_coordinates:
            del candidates_map[l_id]
            for k, v in candidates_map.items():
                if r in v:
                    v.remove(r)

        for k, v in candidates_map.items():
            for connected in grid[k]:
                if connected in known_coordinates:
                    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
                    cx, cy = known_coordinates[connected]
                    adjacent_positions: set[tuple[int, int]] = set()
                    for dx, dy in directions:
                        adjacent_positions.add((cx + dx, cy + dy))
                    for r in v - adjacent_positions:
                        v.remove(r)

    return known_coordinates[light_id]


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle, KNOWN_COORDINATES, LIGHT_ID))
