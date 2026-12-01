# Advent of Code 2026

My solutions to [Advent of Code 2026](https://adventofcode.com/2026), in Python 3.12+.

## Layout

```
aoc/                 shared helpers (parsing, grids, input fetching)
solutions/dayNN/     one folder per day: solution.py, test_solution.py, example.txt
templates/           files copied when scaffolding a new day
new_day.py           scaffold a day (and download its input)
run.py               run one day or all of them
```

## Setup

```sh
python -m venv .venv
.venv\Scripts\activate        # Windows  (source .venv/bin/activate elsewhere)
pip install -e ".[dev]"
```

To auto-download inputs, put your adventofcode.com session cookie in a `.env` file
(it's git-ignored):

```
AOC_SESSION=your_cookie_value
```

## Daily workflow

```sh
python new_day.py 1           # creates solutions/day01/ and fetches input.txt
# paste the puzzle's example into solutions/day01/example.txt
pytest solutions/day01        # check against the example
python run.py 1               # run on the real input
python run.py all             # run everything
```

Puzzle inputs are not committed, as the Advent of Code author asks.
