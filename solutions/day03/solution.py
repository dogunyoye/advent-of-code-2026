"""Advent of Code 2026 - Day 3: https://adventofcode.com/2026/day/3"""

from pathlib import Path

from aoc import ints, lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


def __build_forest(data: list[str]) -> dict:
    row = 0
    forest = {}

    for line in data:
        for col, c in enumerate(line):
            forest[(row, col)] = c
        row += 1
    return forest


def __find_trees(forest: dict) -> list[tuple]:
    trees = []
    for k, v in forest.items():
        if v == '#':
            trees.append(k)
    return sorted(trees, key=lambda x: x[0])


def squared_distance_2d(p1, p2):
    return (p1[0] - p2[0])**2 + (p1[1] - p2[1])**2


def __find_squares(forest: dict) -> int:
    squares = 0
    for k, v in forest.items():
        if v == '#':
            steps = 1
            current_position = k
            while (current_position[0], current_position[1] + steps) in forest:
                next_position: tuple[int, int] = (k[0], k[1] + steps)
                if forest[next_position] == '#':
                    left_corner = (current_position[0] + steps, current_position[1])
                    right_corner = (next_position[0] + steps, next_position[1])
                    if left_corner in forest and right_corner in forest:
                        if forest[left_corner] == '#'and forest[right_corner] == '#':
                            squares += 1
                steps += 1
    return squares


def __is_square(points: list[tuple]) -> bool:
    distances = set()
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            distances.add(squared_distance_2d(points[i], points[j]))
    return len(distances) == 2


def part1(text: str):
    data = parse(text)
    forest = __build_forest(data)
    return __find_squares(forest)


def part2(text: str):
    data = parse(text)
    forest = __build_forest(data)
    trees = __find_trees(forest)
    rotated_squares = 0

    for i in range(len(trees) - 3):
        distances = {}
        for j in range(i + 1, len(trees)):
            if trees[i][0] == trees[j][0]:
                continue
            distance = squared_distance_2d(trees[i], trees[j])
            if distance not in distances:
                distances[distance] = [trees[j]]
            else:
                distances[distance].append(trees[j])

        for k, v in distances.items():
            if 2 * k in distances:
                for a in range(len(v)):
                    for b in range(a + 1, len(v)):
                        for c in distances[2*k]:
                            if __is_square([trees[i], v[a], v[b], c]):
                                rotated_squares += 1

    return __find_squares(forest) + rotated_squares


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
