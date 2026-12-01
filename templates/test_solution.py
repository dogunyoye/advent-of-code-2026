from pathlib import Path

import pytest

from solutions.day{day:02d}.solution import part1, part2

EXAMPLE = (Path(__file__).parent / "example.txt").read_text()


@pytest.mark.skip(reason="fill in expected answer from the puzzle text")
def test_part1_example():
    assert part1(EXAMPLE) == ...


@pytest.mark.skip(reason="fill in expected answer from the puzzle text")
def test_part2_example():
    assert part2(EXAMPLE) == ...
