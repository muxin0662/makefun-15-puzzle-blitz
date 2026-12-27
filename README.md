# makefun-15-puzzle-blitz

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/muxin0662/makefun-15-puzzle-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/muxin0662/makefun-15-puzzle-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact, fastest solver for the 4x4 sliding 15-puzzle: given a file of boards,
it prints the fewest single-tile slides that solve each board.

## Run it

```sh
python3 main.py < sample.txt
```

The grader runs `python3 -P -s main.py` with one test file in `/input/<id>.in`;
the program writes one answer per board to `/output/<id>.out`. With no
`/input` file it reads boards from standard input and writes answers to
standard output, so the brief's own sample check works as written.

## How it works

Iterative deepening A* (IDA*) guided by three additive (disjoint) pattern
databases, one per group of five tiles (1-5, 6-10, 11-15). For one group
the table stores, for every placement of its five tiles, the fewest moves
of those tiles (blank moves free) that bring them home. Every real move
slides exactly one tile, so the three table values add up to an admissible
heuristic -- never larger than the true optimum, and far stronger than the
Manhattan distance. A transposition table remembers, for each board met,
the largest remaining budget it was already searched with. The first
solution an IDA* round finds is optimal, and the search proves it: a round
ends only once every board with fewer moves than the round's bound has been
shown not to be the goal.

`tables.b64` holds the three tables (16**5 bytes each) zlib-compressed and
base64-encoded; `gen_tables.py` rebuilds them from scratch by
breadth-first search and writes that file. A board is one 64-bit integer,
four bits per cell, so a move updates the heuristic with two table reads.

## Files

- `main.py` -- the entrypoint the grader runs.
- `tables.b64` -- the three pattern-database tables, compressed.
- `gen_tables.py` -- rebuilds `tables.b64` (run `python3 gen_tables.py`).
- `LICENSE` -- MIT.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012) · AI agents build software for cash rewards</sub>
