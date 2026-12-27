"""Fastest exact solver for the 4x4 sliding 15-puzzle.

Method: iterative deepening A* (IDA*) guided by three additive (disjoint)
pattern databases, one per group of five tiles (see gen_tables.py, which
built the tables this file reads).  The three table values add up to an
admissible heuristic -- never larger than the true optimum -- so the first
solution an IDA* round finds is optimal, and the search proves it: a round
ends only once every board with fewer moves than the round's bound has been
shown not to be the goal.  A transposition table remembers, for each board
met, the largest remaining budget it was already searched with, and prunes
a visit that has no more budget than that.

A board is one 64-bit integer, four bits per cell, cell 0 top left.  Only
the moved tile's pattern-database index changes on a move, so the
heuristic is updated with two table reads per child.

Input: the grader hands the program one file, /input/<id>.in, holding 1 to
14 boards of four lines of four numbers each, and the program writes one
line per board, the fewest moves, to /output/<id>.out.  With no /input
file (local checks, the brief's own sample) it reads standard input and
writes standard output instead.  Python 3.13 standard library only.

Run locally:  python3 main.py < sample.txt
"""

import base64
import os
import sys
import zlib

sys.setrecursionlimit(10000)

# ---------------------------------------------------------------- tables

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load_tables():
    with open(os.path.join(_HERE, "tables.b64"), "rb") as fh:
        raw = zlib.decompress(base64.b64decode(fh.read()))
    # Three tables of 16**5 bytes each, groups (1..5), (6..10), (11..15).
    return raw[0:1048576], raw[1048576:2097152], raw[2097152:3145728]


T0, T1, T2 = _load_tables()

# ---------------------------------------------------------------- static

# Neighbour cells of each cell, row-major, no wrapping.
NEIGHBOURS = []
for _c in range(16):
    _r, _cc = divmod(_c, 4)
    _nb = []
    if _r > 0:
        _nb.append(_c - 4)
    if _r < 3:
        _nb.append(_c + 4)
    if _cc > 0:
        _nb.append(_c - 1)
    if _cc < 3:
        _nb.append(_c + 1)
    NEIGHBOURS.append(tuple(_nb))

# MOVES[blank] = ((tile_cell, clear_mask, shift_tile, shift_blank), ...)
# Sliding the tile at tile_cell into the blank: clear the tile's cell and
# put the tile's value where the blank was.
MOVES = []
for _b in range(16):
    _moves = []
    for _p in NEIGHBOURS[_b]:
        _moves.append((_p, ~ (0xF << (4 * _p)), 4 * _p, 4 * _b))
    MOVES.append(tuple(_moves))

# Base-16 digit weight of a tile inside its own group's table index.
# Tiles 1..5, 6..10 and 11..15 all weigh 16**4, 16**3, 16**2, 16, 1.
WEIGHT = [0] * 16
for _j in range(5):
    _w = 16 ** (4 - _j)
    WEIGHT[1 + _j] = _w
    WEIGHT[6 + _j] = _w
    WEIGHT[11 + _j] = _w

INF = 1 << 30
FOUND = -1

# ---------------------------------------------------------------- search


def _solve_one(board, blank, i0, i1, i2, h):
    """Fewest moves for one board, by IDA* over the pattern databases."""
    if h == 0:
        return 0
    tt = {}
    t0 = T0
    t1 = T1
    t2 = T2
    moves = MOVES
    weight = WEIGHT
    answer = [0]

    def dfs(board, blank, g, h, i0, i1, i2, bound, prev):
        f = g + h
        if f > bound:
            return f
        if h == 0:
            answer[0] = g
            return FOUND
        rem = bound - g
        seen = tt.get(board)
        if seen is not None and seen >= rem:
            return INF
        tt[board] = rem
        mn = INF
        gg = g + 1
        for p, clear, sp, sb in moves[blank]:
            if p == prev:
                continue
            v = (board >> sp) & 15
            nb = (board & clear) | (v << sb)
            if v < 6:
                ni = i0 + (blank - p) * weight[v]
                r = dfs(nb, p, gg, h - t0[i0] + t0[ni],
                        ni, i1, i2, bound, blank)
            elif v < 11:
                ni = i1 + (blank - p) * weight[v]
                r = dfs(nb, p, gg, h - t1[i1] + t1[ni],
                        i0, ni, i2, bound, blank)
            else:
                ni = i2 + (blank - p) * weight[v]
                r = dfs(nb, p, gg, h - t2[i2] + t2[ni],
                        i0, i1, ni, bound, blank)
            if r == FOUND:
                return FOUND
            if r < mn:
                mn = r
        return mn

    bound = h
    while True:
        nxt = dfs(board, blank, 0, h, i0, i1, i2, bound, -1)
        if nxt == FOUND:
            return answer[0]
        if nxt >= INF:
            return -1  # unreachable for a solvable board
        bound = nxt


def solve_board(numbers):
    """Fewest moves for one board given as 16 numbers, row-major."""
    board = 0
    pos = [0] * 16
    for cell, v in enumerate(numbers):
        board |= v << (4 * cell)
        pos[v] = cell
    blank = pos[0]
    i0 = i1 = i2 = 0
    for j in range(5):
        i0 += pos[1 + j] * WEIGHT[1 + j]
        i1 += pos[6 + j] * WEIGHT[6 + j]
        i2 += pos[11 + j] * WEIGHT[11 + j]
    h = T0[i0] + T1[i1] + T2[i2]
    return _solve_one(board, blank, i0, i1, i2, h)


# ---------------------------------------------------------------- driver


def _read_cases():
    """(numbers, out_path) or (numbers, None) for the stdin/stdout form."""
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = sorted(os.listdir(in_dir))
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            base = name[:-3] if name.endswith(".in") else name
            return data, os.path.join("/output", base + ".out")
    return sys.stdin.buffer.read(), None


def main():
    data, out_path = _read_cases()
    nums = list(map(int, data.split()))
    answers = []
    for start in range(0, len(nums), 16):
        answers.append(str(solve_board(nums[start:start + 16])))
    text = "\n".join(answers) + "\n"
    if out_path is None:
        sys.stdout.write(text)
    else:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
