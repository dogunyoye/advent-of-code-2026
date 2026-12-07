from pathlib import Path

import pytest

from solutions.day06.solution import part1, part2

EXAMPLE = (Path(__file__).parent / "example.txt").read_text()


def test_part1_example():
    assert part1(EXAMPLE) == 6


def test_part2_example():
    known_coordinates = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
    light_id = 7
    assert part2(EXAMPLE, known_coordinates, light_id) == (12, 22)
