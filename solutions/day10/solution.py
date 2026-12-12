"""Advent of Code 2026 - Day 10: https://adventofcode.com/2026/day/10"""

import heapq
from collections import deque
from pathlib import Path

from aoc import ints, lines  # noqa: F401

HERE = Path(__file__).parent

Position = tuple[int, int]
Region = dict[Position, str]
DistanceMap = dict[Position, int]


def parse(text: str):
    return lines(text)


def _build_regions(data: list[str]) -> list[Region]:
    regions = []
    region = {}
    row = 0

    for line in data:
        if line == '':
            regions.append(region)
            region = {}
            row = 0
            continue

        for col, c in enumerate(line):
            region[(row, col)] = c
        row += 1

    regions.append(region)
    return regions


def _print_regions(regions: list[Region]):
    for region in regions:
        max_row = max(k[0] for k in region)
        max_col = max(k[1] for k in region)
        for r in range(max_row + 1):
            for c in range(max_col + 1):
                print(region[(r, c)], end='')
            print()
        print()


def _find_robot_starts_and_shelters(region: Region):
    robot_starts = []
    shelters = []

    for pos, c in region.items():
        if c == '@':
            robot_starts.append(pos)
        elif c == 'S':
            shelters.append(pos)

    return robot_starts, shelters


def _all_robots_in_shelter(
    robot_positions: tuple[Position, ...], shelters: list[Position]
) -> bool:
    for i, robot_pos in enumerate(robot_positions):
        if robot_pos != shelters[i]:
            return False
    return True


def _bfs(start: Position, shelter: Position, region: Region) -> int:
    queue = deque([(start, 0)])
    visited = {start}

    while queue:
        (row, col), steps = queue.popleft()
        if (row, col) == shelter:
            return steps

        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_pos = (row + dr, col + dc)
            if new_pos in region and new_pos not in visited and region[new_pos] != '#':
                visited.add(new_pos)
                queue.append((new_pos, steps + 1))

    raise ValueError(f"No path found from {start} to {shelter}")


def _distance_map(shelter: Position, region: Region) -> DistanceMap:
    queue = deque([shelter])
    distance_map = {shelter: 0}

    while queue:
        row, col = queue.popleft()
        steps = distance_map[(row, col)]

        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_pos = (row + dr, col + dc)
            if new_pos in region and new_pos not in distance_map and region[new_pos] != '#':
                distance_map[new_pos] = steps + 1
                queue.append(new_pos)

    return distance_map


def _pair_with_shelters(
    robot_positions: list[Position], shelters: list[Position], region: Region
) -> tuple[list[Position], list[DistanceMap]]:
    # pair each robot with the shelter whose map (its sealed section) contains it,
    # so the returned shelters[i] and distance_maps[i] both belong to robot_positions[i]
    maps_by_shelter = {shelter: _distance_map(shelter, region) for shelter in shelters}
    paired = [
        next(shelter for shelter, dmap in maps_by_shelter.items() if pos in dmap)
        for pos in robot_positions
    ]
    return paired, [maps_by_shelter[shelter] for shelter in paired]


def _heuristic(robot_positions: tuple[Position, ...], distance_maps: list[DistanceMap]) -> int:
    return max(distance_maps[i][robot_pos] for i, robot_pos in enumerate(robot_positions))


def _astar(robot_positions: list[Position], shelters: list[Position], region: Region) -> int:
    shelters, distance_maps = _pair_with_shelters(robot_positions, shelters, region)

    start = tuple(robot_positions)
    open_list = [(_heuristic(start, distance_maps), 0, start)]
    closed_set = set()

    while open_list:
        _, steps, state = heapq.heappop(open_list)
        if _all_robots_in_shelter(state, shelters):
            return steps

        if state in closed_set:
            continue
        closed_set.add(state)

        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_state = tuple(
                (row + dr, col + dc) if (row + dr, col + dc) in distance_maps[i] else (row, col)
                for i, (row, col) in enumerate(state)
            )
            if new_state not in closed_set:
                priority = steps + 1 + _heuristic(new_state, distance_maps)
                heapq.heappush(open_list, (priority, steps + 1, new_state))

    raise ValueError("No solution found")


def part1(text: str):
    data = parse(text)
    regions = _build_regions(data)
    result = 1

    for region in regions:
        robot_starts, shelters = _find_robot_starts_and_shelters(region)
        shelters, _ = _pair_with_shelters(robot_starts, shelters, region)
        region_steps = 0
        for start, shelter in zip(robot_starts, shelters, strict=True):
            region_steps += _bfs(start, shelter, region)
        result *= region_steps

    return result


def part2(text: str):
    data = parse(text)
    regions = _build_regions(data)
    result = 1
    for region in regions:
        robot_starts, shelters = _find_robot_starts_and_shelters(region)
        region_steps = _astar(robot_starts, shelters, region)
        result *= region_steps

    return result


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
