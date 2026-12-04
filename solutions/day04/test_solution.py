from pathlib import Path

import pytest

from solutions.day04.solution import part1, part2

EXAMPLE = (Path(__file__).parent / "example.txt").read_text()
EXAMPLE_2 = (Path(__file__).parent / "example2.txt").read_text()


def test_part1_example():
    assert part1(EXAMPLE) == 5


def test_part2_example():
    assert part2(EXAMPLE_2) == 16
