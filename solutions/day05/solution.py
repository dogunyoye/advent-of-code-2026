"""Advent of Code 2026 - Day 5: https://adventofcode.com/2026/day/5"""
import re
from collections import deque
from pathlib import Path

from aoc import ints, lines  # noqa: F401

HERE = Path(__file__).parent


def parse(text: str):
    return lines(text)


def _press_button(button: str, screen_value: int) -> int:
    new_screen_value = 0

    if "*" in button:
        multiplier = int(re.findall( r'\\*(\d+)', button)[0])
        new_screen_value = multiplier * screen_value
    elif "/" in button:
        divisor = int(re.findall(r'/(\d+)', button)[0])
        new_screen_value =  int(screen_value / divisor)
    elif "->" in button:
        left, right = re.findall(r'(\d+)->(\d+)', button)[0]
        new_screen_value =  int(str(screen_value).replace(left, right))
    elif "oct" in button:
        new_screen_value = int(oct(screen_value)[2:])
    elif "bksp" in button:
        if screen_value >= 10:
            new_screen_value = int(str(screen_value)[:-1])
    else:
        append_value = re.findall(r'(\d+)', button)[0]
        if screen_value == 0:
            new_screen_value = int(append_value)
        else:
            new_screen_value = int(str(screen_value) + append_value)

    # can only display a maximum of 4 digits (part 2)
    if new_screen_value > 9999:
        return screen_value

    return new_screen_value


def _at_most_three_presses(buttons: list[str], button: str, screen_value: int, num_presses: int) -> set[int]:
    if num_presses == 0:
        return {screen_value}

    sv = _press_button(button, screen_value)
    results = {sv}
    for b in buttons:
        results.update(_at_most_three_presses(buttons, b, sv, num_presses - 1))
    return results


def _press_until_overflow(buttons: list[str], button: str) -> set[int]:
    queue = deque()
    queue.append((button, 0))
    seen = {(button, 0)}
    results = set()

    while queue:
        b, sv = queue.popleft()
        new_sv = _press_button(b, sv)

        results.add(new_sv)

        for next_b in buttons:
            if (next_b, new_sv) not in seen:
                seen.add((next_b, new_sv))
                queue.append((next_b, new_sv))

    return results


def part1(text: str):
    data = parse(text)
    buttons = data[0].split(" ")
    distinct_screen_values = set()

    for num_presses in range(1, 4):
        for button in buttons:
            distinct_screen_values.update(_at_most_three_presses(buttons, button, 0, num_presses))

    return sum(distinct_screen_values)


def part2(text: str):
    data = parse(text)
    buttons = data[0].split(" ")
    distinct_screen_values = set()

    for button in buttons:
        distinct_screen_values.update(_press_until_overflow(buttons, button))

    return sum(distinct_screen_values)


if __name__ == "__main__":
    puzzle = (HERE / "input.txt").read_text()
    print("Part 1:", part1(puzzle))
    print("Part 2:", part2(puzzle))
