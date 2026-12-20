from pathlib import Path

from solutions.day07.solution import part1

EXAMPLE = (Path(__file__).parent / "example.txt").read_text()


def test_part1_example():
    assert part1(EXAMPLE) == (10185, 13797)
