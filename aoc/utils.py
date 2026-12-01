"""Small parsing and grid helpers that come up again and again."""

from __future__ import annotations

import re
import time
from collections.abc import Callable, Iterator
from functools import wraps
from typing import Any

_INT_RE = re.compile(r"-?\d+")


def ints(text: str) -> list[int]:
    """Return every (possibly negative) integer found in ``text``."""
    return [int(n) for n in _INT_RE.findall(text)]


def lines(text: str) -> list[str]:
    """Split text into lines, dropping a trailing empty line."""
    return text.strip("\n").splitlines()


def grid(text: str) -> dict[complex, str]:
    """Parse a character grid into ``{x + y*1j: char}``.

    Complex numbers make movement easy: ``pos + 1`` is right, ``pos + 1j`` is down,
    and multiplying a direction by ``1j`` turns it clockwise.
    """
    return {
        complex(x, y): ch
        for y, row in enumerate(lines(text))
        for x, ch in enumerate(row)
    }


def neighbours4(pos: complex) -> Iterator[complex]:
    for d in (1, -1, 1j, -1j):
        yield pos + d


def neighbours8(pos: complex) -> Iterator[complex]:
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                yield pos + complex(dx, dy)


def timed(func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator that prints how long a call took."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = (time.perf_counter() - start) * 1000
        print(f"  {func.__name__}: {result}  ({elapsed:.1f} ms)")
        return result

    return wrapper
