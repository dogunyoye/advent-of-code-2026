from pathlib import Path

from solutions.day10.solution import part1, part2

EXAMPLE = (Path(__file__).parent / "example.txt").read_text()


def test_part1_example():
    assert part1(EXAMPLE) == 48384


def test_part2_example():
    assert part2(EXAMPLE) == 11424
