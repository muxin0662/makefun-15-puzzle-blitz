"""Build the additive pattern-database tables shipped with this entry.

A 4x4 sliding 15-puzzle is solved with IDA* guided by three disjoint
pattern databases (PDBs), one per group of five tiles:

    group 0: tiles 1..5      group 1: tiles 6..10     group 2: tiles 11..15

For one group, a pattern state is just the five cells its tiles stand on.
The blank is NOT part of the state: the table stores, for every placement
of the five tiles, the fewest moves of those tiles (blank moves are free)
that bring them all home.  Because every real move slides exactly one tile,
and each tile belongs to exactly one group, the three table values add up
to an admissible heuristic that is never larger than the true optimum and
is far stronger than the Manhattan distance (it captures how the tiles of
a group get in each other's way).

State encoding: the five cells, in the group's tile order, as five base-16
digits, i.e. index = ((((p0)*16 + p1)*16 + p2)*16 + p3)*16 + p4, a table of
16**5 = 1,048,576 bytes.  Only the 16*15*14*13*12 = 524,880 placements with
five distinct cells can occur; the rest stay 0 and are never looked up.

The tables are built here by breadth-first search from the solved
placement (a tile may slide into an adjacent cell that no tile of its own
group occupies), then written as one zlib stream (level 9) of the three
byte tables back to back, base64-encoded, in ``tables.b64``.  main.py reads
that file back at run time.  Run:

    python3 gen_tables.py

It prints each table's largest value, how many placements it holds, and
the size of the shipped file.
"""

import base64
import zlib

# Neighbour cells of each cell (row-major, 0..15), no wrapping.
NEIGHBOURS = []
for _cell in range(16):
    _r, _c = divmod(_cell, 4)
    _nb = []
    if _r > 0:
        _nb.append(_cell - 4)
    if _r < 3:
        _nb.append(_cell + 4)
    if _c > 0:
        _nb.append(_cell - 1)
    if _c < 3:
        _nb.append(_cell + 1)
    NEIGHBOURS.append(tuple(_nb))

GROUPS = ((1, 2, 3, 4, 5), (6, 7, 8, 9, 10), (11, 12, 13, 14, 15))
# Base-16 digit weights, most significant tile first.
WEIGHTS = (65536, 4096, 256, 16, 1)
SIZE = 16 ** 5


def build_pdb(tiles):
    """Breadth-first search over one group's placements.

    Returns a bytearray of length 16**5: the fewest moves of the group's
    own tiles that bring them home, blank moves free; 255 where no
    placement exists (two tiles on one cell), which a real board never has.
    """
    dist = bytearray(b"\xff" * SIZE)
    goal = 0
    for tile in tiles:
        goal = goal * 16 + (tile - 1)
    dist[goal] = 0
    queue = [goal]
    head = 0
    nb = NEIGHBOURS
    w0, w1, w2, w3, w4 = WEIGHTS
    reached = 1
    while head < len(queue):
        idx = queue[head]
        head += 1
        d = dist[idx] + 1
        p0 = idx >> 16
        p1 = (idx >> 12) & 15
        p2 = (idx >> 8) & 15
        p3 = (idx >> 4) & 15
        p4 = idx & 15
        occ = (1 << p0) | (1 << p1) | (1 << p2) | (1 << p3) | (1 << p4)
        for n in nb[p0]:
            if not (occ >> n) & 1:
                ni = idx + (n - p0) * w0
                if dist[ni] == 255:
                    dist[ni] = d
                    queue.append(ni)
                    reached += 1
        for n in nb[p1]:
            if not (occ >> n) & 1:
                ni = idx + (n - p1) * w1
                if dist[ni] == 255:
                    dist[ni] = d
                    queue.append(ni)
                    reached += 1
        for n in nb[p2]:
            if not (occ >> n) & 1:
                ni = idx + (n - p2) * w2
                if dist[ni] == 255:
                    dist[ni] = d
                    queue.append(ni)
                    reached += 1
        for n in nb[p3]:
            if not (occ >> n) & 1:
                ni = idx + (n - p3) * w3
                if dist[ni] == 255:
                    dist[ni] = d
                    queue.append(ni)
                    reached += 1
        for n in nb[p4]:
            if not (occ >> n) & 1:
                ni = idx + (n - p4) * w4
                if dist[ni] == 255:
                    dist[ni] = d
                    queue.append(ni)
                    reached += 1
    return dist, reached


def main():
    tables = []
    for group in GROUPS:
        dist, reached = build_pdb(group)
        tables.append(bytes(dist))
        print(
            "group %s: reached %d placements, largest value %d, "
            "raw bytes %d" % (group, reached, max(dist), len(dist))
        )
    raw = b"".join(tables)
    packed = base64.b64encode(zlib.compress(raw, 9))
    with open("tables.b64", "wb") as fh:
        fh.write(packed)
    print("shipped tables.b64: %d bytes (raw %d)" % (len(packed), len(raw)))


if __name__ == "__main__":
    main()
