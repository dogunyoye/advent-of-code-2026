"""Advent of Code 2026 - Day 9: https://adventofcode.com/2026/day/9"""

from pathlib import Path

from aoc import lines

HERE = Path(__file__).parent
TRACE_COST = {"|" : 2, "-" : 3, "F" : 5, "7" : 7, "L": 11, "J": 13}


def parse(text: str):
    return lines(text)


def _build_mainboard(data) -> dict[tuple[int, int], str]:
    # Implement the logic to build the mainboard from the parsed data
    mainboard = {}
    for row, line in enumerate(data):
        for col, c in enumerate(line):
            mainboard[(row, col)] = c
    return mainboard


def _print_mainboard(mainboard: dict[tuple[int, int], str]):
    max_row = max(k[0] for k in mainboard)
    max_col = max(k[1] for k in mainboard)
    for r in range(max_row + 1):
        for c in range(max_col + 1):
            print(mainboard.get((r, c), '.'), end='')
        print()
    print()


def _walk_loop(mainboard, start: tuple[int, int], visited: set[tuple[int, int]]) -> int | None:
    """Follow the traces from `start` until we get back to it or reach a dead end.

    On the first dead end, go back to `start` and walk its other side.
    Returns the number of cells in the loop if we arrive back at `start`,
    or None if both sides reach a dead end (the path is still open).

    Adds every cell on the walked path, including `start`, to `visited`.
    """

    directions = {
        "|": [(-1, 0), (1, 0)],
        "-": [(0, -1), (0, 1)],
        "F": [(0, 1), (1, 0)],
        "7": [(0, -1), (1, 0)],
        "L": [(0, 1), (-1, 0)],
        "J": [(0, -1), (-1, 0)],
    }

    visited.add(start)
    previous = start
    dr, dc = directions[mainboard[start]][0]
    current = (start[0] + dr, start[1] + dc)
    steps = 1
    dead_ends = 0

    while current != start:
        trace = mainboard.get(current)          # None if off the board
        # dead end: '.', '#', off the board, or a trace that doesn't open back towards previous
        if trace not in directions or not any(
            (current[0] + dr, current[1] + dc) == previous for dr, dc in directions[trace]
        ):
            dead_ends += 1
            if dead_ends == 2:
                return None
            dr, dc = directions[mainboard[start]][1]
            current = (start[0] + dr, start[1] + dc)
            previous = start
            continue

        visited.add(current)
        # of current's two openings, pick the one that doesn't lead to `previous`
        a, b = ((current[0] + dr, current[1] + dc) for dr, dc in directions[trace])
        next_cell = b if a == previous else a
        # move: previous, current = current, next_cell
        previous, current = current, next_cell
        steps += 1

    return steps


def _has_early_loop(mainboard, start_cells, total_cells) -> bool:
    visited = set()
    for k in start_cells:
        if k not in visited:
            steps = _walk_loop(mainboard, k, visited)
            if steps is not None and steps < total_cells:
                return True
    return False


def _points_in(neighbours: dict[str, str], side: str) -> bool:
    # does the neighbour on this side have a trace opening towards this cell?
    if side not in neighbours:
        return False
    if side == "u":
        return neighbours["u"] in ("|", "F", "7")
    if side == "d":
        return neighbours["d"] in ("|", "L", "J")
    if side == "l":
        return neighbours["l"] in ("-", "F", "L")
    return neighbours["r"] in ("-", "7", "J")


def _calculate_position_factor(position: tuple[int, int]) -> int:
    return 1 + position[0] + (1000 * position[1])


def _possible_traces(mainboard: dict[tuple[int, int], str], position: tuple[int, int]) -> list[str]:
    # every trace that could go in the empty cell at `position`, given its neighbours
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
    neighbours = {}
    for dr, dc in directions:
        nr, nc = position[0] + dr, position[1] + dc
        if (nr, nc) in mainboard and mainboard[(nr, nc)] != '#':
            if (dr, dc) == (-1, 0):  # up
                neighbours["u"] = mainboard[(nr, nc)]
            elif (dr, dc) == (1, 0):  # down
                neighbours["d"] = mainboard[(nr, nc)]
            elif (dr, dc) == (0, -1):  # left
                neighbours["l"] = mainboard[(nr, nc)]
            elif (dr, dc) == (0, 1):  # right
                neighbours["r"] = mainboard[(nr, nc)]

    # several traces can fit while a neighbour is still empty, so collect every
    # trace that fits; the caller decides what to do with one, several or none
    matches = []

    if (
        "l" in neighbours and "r" in neighbours
        and (
            neighbours["l"] == "L" and neighbours["r"] == "7"
            or neighbours["l"] == "F" and neighbours["r"] == "7"
            or neighbours["l"] == "F" and neighbours["r"] == "J"
            or neighbours["l"] == "-" and neighbours["r"] == "-"
            or neighbours["l"] == "-" and neighbours["r"] == "7"
            or neighbours["l"] == "-" and neighbours["r"] == "J"
            or neighbours["l"] == "L" and neighbours["r"] == "J"
            or neighbours["l"] == "-" and neighbours["r"] == "."
            or neighbours["l"] == "F" and neighbours["r"] == "-"
            or neighbours["l"] == "F" and neighbours["r"] == "."
            or neighbours["l"] == "L" and neighbours["r"] == "-"
            or neighbours["l"] == "L" and neighbours["r"] == "."
            or neighbours["l"] == "." and neighbours["r"] == "-"
            or neighbours["l"] == "." and neighbours["r"] == "7"
            or neighbours["l"] == "." and neighbours["r"] == "J"
            or neighbours["l"] == "." and neighbours["r"] == "."
        )
        # the other two sides must not have a trace pointing at this cell
        and not _points_in(neighbours, "u") and not _points_in(neighbours, "d")
    ):
        matches.append('-')

    if (
        "u" in neighbours and "d" in neighbours
        and (
            neighbours["u"] == "F" and neighbours["d"] == "L"
            or neighbours["u"] == "F" and neighbours["d"] == "J"
            or neighbours["u"] == "7" and neighbours["d"] == "L"
            or neighbours["u"] == "7" and neighbours["d"] == "J"
            or neighbours["u"] == "|" and neighbours["d"] == "|"
            or neighbours["u"] == "|" and neighbours["d"] == "J"
            or neighbours["u"] == "|" and neighbours["d"] == "L"
            or neighbours["u"] == "|" and neighbours["d"] == "."
            or neighbours["u"] == "F" and neighbours["d"] == "|"
            or neighbours["u"] == "F" and neighbours["d"] == "."
            or neighbours["u"] == "7" and neighbours["d"] == "|"
            or neighbours["u"] == "7" and neighbours["d"] == "."
            or neighbours["u"] == "." and neighbours["d"] == "|"
            or neighbours["u"] == "." and neighbours["d"] == "L"
            or neighbours["u"] == "." and neighbours["d"] == "J"
            or neighbours["u"] == "." and neighbours["d"] == "."
        )
        # the other two sides must not have a trace pointing at this cell
        and not _points_in(neighbours, "l") and not _points_in(neighbours, "r")
    ):
        matches.append('|')

    if (
        "r" in neighbours and "d" in neighbours
        and (
            neighbours["r"] == "-" and neighbours["d"] == "|"
            or neighbours["r"] == "-" and neighbours["d"] == "J"
            or neighbours["r"] == "7" and neighbours["d"] == "J"
            or neighbours["r"] == "J" and neighbours["d"] == "J"
            or neighbours["r"] == "-" and neighbours["d"] == "L"
            or neighbours["r"] == "-" and neighbours["d"] == "."
            or neighbours["r"] == "7" and neighbours["d"] == "|"
            or neighbours["r"] == "7" and neighbours["d"] == "L"
            or neighbours["r"] == "7" and neighbours["d"] == "."
            or neighbours["r"] == "J" and neighbours["d"] == "|"
            or neighbours["r"] == "J" and neighbours["d"] == "L"
            or neighbours["r"] == "J" and neighbours["d"] == "."
            or neighbours["r"] == "." and neighbours["d"] == "|"
            or neighbours["r"] == "." and neighbours["d"] == "L"
            or neighbours["r"] == "." and neighbours["d"] == "J"
            or neighbours["r"] == "." and neighbours["d"] == "."
        )
        # the other two sides must not have a trace pointing at this cell
        and not _points_in(neighbours, "u") and not _points_in(neighbours, "l")
    ):
        matches.append('F')

    if (
        "l" in neighbours and "d" in neighbours
        and (
            neighbours["l"] == "-" and neighbours["d"] == "|"
            or neighbours["l"] == "-" and neighbours["d"] == "L"
            or neighbours["l"] == "F" and neighbours["d"] == "|"
            or neighbours["l"] == "F" and neighbours["d"] == "L"
            or neighbours["l"] == "-" and neighbours["d"] == "J"
            or neighbours["l"] == "-" and neighbours["d"] == "."
            or neighbours["l"] == "F" and neighbours["d"] == "J"
            or neighbours["l"] == "F" and neighbours["d"] == "."
            or neighbours["l"] == "L" and neighbours["d"] == "|"
            or neighbours["l"] == "L" and neighbours["d"] == "L"
            or neighbours["l"] == "L" and neighbours["d"] == "J"
            or neighbours["l"] == "L" and neighbours["d"] == "."
            or neighbours["l"] == "." and neighbours["d"] == "|"
            or neighbours["l"] == "." and neighbours["d"] == "L"
            or neighbours["l"] == "." and neighbours["d"] == "J"
            or neighbours["l"] == "." and neighbours["d"] == "."
        )
        # the other two sides must not have a trace pointing at this cell
        and not _points_in(neighbours, "u") and not _points_in(neighbours, "r")
    ):
        matches.append('7')

    if (
        "u" in neighbours and "r" in neighbours
        and (
            neighbours["u"] == "|" and neighbours["r"] == "-"
            or neighbours["u"] == "|" and neighbours["r"] == "J"
            or neighbours["u"] == "|" and neighbours["r"] == "7"
            or neighbours["u"] == "F" and neighbours["r"] == "J"
            or neighbours["u"] == "F" and neighbours["r"] == "7"
            or neighbours["u"] == "F" and neighbours["r"] == "-"
            or neighbours["u"] == "7" and neighbours["r"] == "-"
            or neighbours["u"] == "7" and neighbours["r"] == "J"
            or neighbours["u"] == "7" and neighbours["r"] == "7"
            or neighbours["u"] == "|" and neighbours["r"] == "."
            or neighbours["u"] == "F" and neighbours["r"] == "."
            or neighbours["u"] == "7" and neighbours["r"] == "."
            or neighbours["u"] == "." and neighbours["r"] == "-"
            or neighbours["u"] == "." and neighbours["r"] == "7"
            or neighbours["u"] == "." and neighbours["r"] == "J"
            or neighbours["u"] == "." and neighbours["r"] == "."
        )
        # the other two sides must not have a trace pointing at this cell
        and not _points_in(neighbours, "d") and not _points_in(neighbours, "l")
    ):
        matches.append('L')

    if (
        "u" in neighbours and "l" in neighbours
        and (
            neighbours["u"] == "|" and neighbours["l"] == "-"
            or neighbours["u"] == "|" and neighbours["l"] == "L"
            or neighbours["u"] == "F" and neighbours["l"] == "-"
            or neighbours["u"] == "|" and neighbours["l"] == "F"
            or neighbours["u"] == "F" and neighbours["l"] == "L"
            or neighbours["u"] == "|" and neighbours["l"] == "."
            or neighbours["u"] == "F" and neighbours["l"] == "F"
            or neighbours["u"] == "F" and neighbours["l"] == "."
            or neighbours["u"] == "7" and neighbours["l"] == "-"
            or neighbours["u"] == "7" and neighbours["l"] == "F"
            or neighbours["u"] == "7" and neighbours["l"] == "L"
            or neighbours["u"] == "7" and neighbours["l"] == "."
            or neighbours["u"] == "." and neighbours["l"] == "-"
            or neighbours["u"] == "." and neighbours["l"] == "F"
            or neighbours["u"] == "." and neighbours["l"] == "L"
            or neighbours["u"] == "." and neighbours["l"] == "."
        )
        # the other two sides must not have a trace pointing at this cell
        and not _points_in(neighbours, "d") and not _points_in(neighbours, "r")
    ):
        matches.append('J')

    return matches


def _deduce_traces(
    mainboard: dict[tuple[int, int], str]
) -> tuple[dict[tuple[int, int], str], set[tuple[int, int]]]:
    mainboard = dict(mainboard)
    deducing = True
    newly_deduced = set()

    while deducing:
        deducing = False
        for k, v in mainboard.items():
            if v == '.':
                matches = _possible_traces(mainboard, k)
                if len(matches) == 1:
                    mainboard[k] = matches[0]
                    newly_deduced.add(k)
                    deducing = True

    return mainboard, newly_deduced


def _solve(
    mainboard: dict[tuple[int, int], str],
    total_cells: int,
    guessed: tuple[int, int] | None = None,
) -> dict[tuple[int, int], str] | None:
    # 1. fill every cell that has exactly one possible trace
    mainboard, newly_deduced = _deduce_traces(mainboard)

    if guessed is not None:
        newly_deduced.add(guessed)

    # 2. a closed loop smaller than the whole board means an earlier guess was
    #    wrong, so give up on this branch now rather than filling the rest.
    #    Any new loop must pass through a cell filled in this call, so only walk from those.
    if _has_early_loop(mainboard, newly_deduced, total_cells):
        return None

    options = {}
    for k, v in mainboard.items():
        if v == '.':
            matches = _possible_traces(mainboard, k)
            options[k] = matches
            if len(matches) == 0:
                return None

    if options:
        k = min(options, key=lambda k: len(options[k]))
        for option in options[k]:
            copy = dict(mainboard)
            copy[k] = option
            result = _solve(copy, total_cells, k)
            if result is not None:
                return result
        return None

    start = next(k for k, v in mainboard.items() if v != '#')
    steps = _walk_loop(mainboard, start, set())
    if steps != total_cells:
        return None

    return mainboard


def part1(text: str):
    data = parse(text)
    microseconds = 0
    mainboard, _ = _deduce_traces(_build_mainboard(data))

    for k, v in mainboard.items():
        if v in TRACE_COST:
            microseconds += TRACE_COST[v] * _calculate_position_factor(k)

    return microseconds


def part2(text: str):
    data = parse(text)
    microseconds = 0
    mainboard = _build_mainboard(data)

    total_cells = 0
    for v in mainboard.values():
        if v in TRACE_COST or v == '.':
            total_cells += 1

    solved = _solve(mainboard, total_cells)
    if solved is None:
        raise ValueError("No valid arrangement of traces exists for this board")
    for k, v in solved.items():
        if v in TRACE_COST:
            microseconds += TRACE_COST[v] * _calculate_position_factor(k)

    return microseconds


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
