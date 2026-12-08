"""Advent of Code 2026 - Day 7: https://adventofcode.com/2026/day/7

Part 2: every rule is a linear equation between positions:

    A is at x,y           ->  A = (x, y)
    A is +dx,+dy from B   ->  A = B + (dx, dy)
    M is between A and B  ->  2M = A + B

In the real input every midpoint is exact (A + B is always even), so the whole
thing is an ordinary linear system. Offset rules are folded together first with a
weighted union-find (which also merges locations that have two rules), then the
remaining equations are solved by exact Gaussian elimination.
"""

from fractions import Fraction
from pathlib import Path

from aoc import lines

HERE = Path(__file__).parent

Vec = tuple[int, int]


def parse(text: str):
    at: list[tuple[str, Vec]] = []
    offsets: list[tuple[str, str, Vec]] = []
    mids: list[tuple[str, str, str]] = []
    for line in lines(text):
        p = line.split()
        if "is at" in line:
            x, y = map(int, p[3].split(","))
            at.append((p[0], (x, y)))
        elif "is between" in line:
            mids.append((p[0], p[3], p[5]))
        elif "from" in line:
            dx, dy = map(int, p[2].split(","))
            offsets.append((p[0], p[4], (dx, dy)))
        else:
            raise ValueError(f"unrecognised rule: {line}")
    return at, offsets, mids


class OffsetGroups:
    """Weighted union-find: pos[v] == pos[find(v)] + offset[v]."""

    def __init__(self):
        self.parent: dict[str, str] = {}
        self.offset: dict[str, Vec] = {}

    def find(self, v: str) -> str:
        if v not in self.parent:
            self.parent[v], self.offset[v] = v, (0, 0)
        p = self.parent[v]
        if p != v:
            root = self.find(p)
            po, vo = self.offset[p], self.offset[v]
            self.offset[v] = (vo[0] + po[0], vo[1] + po[1])
            self.parent[v] = root
        return self.parent[v]

    def link(self, a: str, b: str, d: Vec) -> None:
        """Record pos[a] == pos[b] + d."""
        ra, rb = self.find(a), self.find(b)
        oa, ob = self.offset[a], self.offset[b]
        if ra == rb:
            if (oa[0] - ob[0], oa[1] - ob[1]) != d:
                raise ValueError(f"contradictory offset rules for {a} and {b}")
            return
        self.parent[ra] = rb
        self.offset[ra] = (ob[0] + d[0] - oa[0], ob[1] + d[1] - oa[1])


class LinearSystem:
    """Incremental exact Gaussian elimination, keeping rows fully reduced.

    Each row is ``sum(coeff * var) == rhs`` with a 2D right-hand side; x and y share
    the same coefficients, so both axes are solved at once.
    """

    def __init__(self):
        self.rows: dict[str, tuple[dict[str, Fraction], list[Fraction]]] = {}

    def add(self, coeffs: dict[str, int], rhs: Vec) -> None:
        row = {v: Fraction(c) for v, c in coeffs.items() if c}
        r = [Fraction(rhs[0]), Fraction(rhs[1])]
        for pivot, (prow, prhs) in self.rows.items():
            f = row.get(pivot)
            if f:
                for v, c in prow.items():
                    row[v] = row.get(v, 0) - f * c
                r = [r[0] - f * prhs[0], r[1] - f * prhs[1]]
                row = {v: c for v, c in row.items() if c}
        if not row:
            if any(r):
                raise ValueError("rules are inconsistent")
            return  # redundant rule
        pivot = min(row)
        f = row[pivot]
        row = {v: c / f for v, c in row.items()}
        r = [r[0] / f, r[1] / f]
        for prow, prhs in self.rows.values():
            h = prow.get(pivot)
            if h:
                for v, c in row.items():
                    prow[v] = prow.get(v, 0) - h * c
                prhs[0] -= h * r[0]
                prhs[1] -= h * r[1]
                for v in [v for v, c in prow.items() if not c]:
                    del prow[v]
        self.rows[pivot] = (row, r)

    def value(self, var: str) -> tuple[Fraction, Fraction] | None:
        """The variable's value, or None if the rules don't pin it down."""
        entry = self.rows.get(var)
        if entry is None or len(entry[0]) != 1:
            return None
        return entry[1][0], entry[1][1]


def solve(text: str):
    """Return a function mapping a location name to its position (or None)."""
    at, offsets, mids = parse(text)

    groups = OffsetGroups()
    for a, b, d in offsets:
        groups.link(a, b, d)

    # Variables are group roots: pos[v] = root + offset[v].
    system = LinearSystem()
    for name, (x, y) in at:
        root, (ox, oy) = groups.find(name), groups.offset[name]
        system.add({root: 1}, (x - ox, y - oy))
    for m, a, b in mids:
        coeffs: dict[str, int] = {}
        rhs = [0, 0]
        for v, c in ((m, 2), (a, -1), (b, -1)):
            root = groups.find(v)
            coeffs[root] = coeffs.get(root, 0) + c
            rhs = [rhs[i] - c * groups.offset[v][i] for i in range(2)]
        system.add(coeffs, (rhs[0], rhs[1]))

    def position(name: str) -> Vec | None:
        root = groups.find(name)
        value = system.value(root)
        if value is None:
            return None
        x, y = value[0] + groups.offset[name][0], value[1] + groups.offset[name][1]
        if x.denominator != 1 or y.denominator != 1:
            raise ValueError(f"{name} lands on a non-integer position")
        return int(x), int(y)

    return position


def _find_SHOVEL_position(instructions: dict[str, str], location: str, positions: dict) -> dict[str, tuple]:
    positions = dict(positions)
    instruction  = instructions[location]
    parts = instruction.split()

    if "is between" in instruction:
        first = parts[3]
        second = parts[5]
        if first not in positions:
            positions = _find_SHOVEL_position(instructions, first, positions)
        if second not in positions:
            positions = _find_SHOVEL_position(instructions, second, positions)

        positions[location] = (
            (positions[first][0] + positions[second][0]) // 2,
            (positions[first][1] + positions[second][1]) // 2,
        )
    elif "from" in instruction:
        root = parts[4]
        if root not in positions:
            positions = _find_SHOVEL_position(instructions, root, positions)
        offsets = parts[2].split(",")
        dx, dy = int(offsets[0]), int(offsets[1])
        positions[location] = (positions[root][0] + dx, positions[root][1] + dy)
    elif "is at" in instruction:
        coordinates = parts[3].split(",")
        positions[parts[0]] = (int(coordinates[0]), int(coordinates[1]))

    return positions


def part1(text: str):
    data = lines(text)
    instruction_map = {}
    for instruction in data:
        parts = instruction.split()
        instruction_map[parts[0]] = instruction

    positions = _find_SHOVEL_position(instruction_map, "SHOVEL", {})
    return positions["SHOVEL"]


def part2(text: str):
    return solve(text)("X")


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
