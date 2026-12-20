#!/usr/bin/env python

from math import prod

from matrix import *
from utils import pp, pp_day, time_it
from collections import deque

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


@dataclass
class Room:
    name: str
    mundane: Matrix
    recursive: Matrix


def parse_content(content: str) -> dict[str, Room]:
    regions = content.split("\n\n\n")

    def create_room(region: str) -> Room:
        parts = region.split("\n\n")
        room = parts[0][6:7]

        mat = [list(line) for line in parts[1].splitlines()]
        w = len(mat[0])
        h = len(mat)
        recursive = Matrix(w, h, mat, {})

        mat = [list(line) for line in parts[2].splitlines()]
        w = len(mat[0])
        h = len(mat)
        mundane = Matrix(w, h, mat, {})

        return Room(room, mundane, recursive)

    res: dict[str, Room] = {}
    for region in regions:
        room = create_room(region)
        res[room.name] = room

    return res


def p1(content: str) -> int:
    rooms = parse_content(content)
    main = rooms["T"]
    w = main.recursive.w
    h = main.recursive.h
    w_big = w**2
    h_big = h**2

    def get_at(p: Point) -> str:
        (x, y) = p
        if x < 0 or x >= w_big or y < 0 or y >= h_big:
            return main.recursive.border
        x0, x1 = divmod(x, w)
        y0, y1 = divmod(y, h)

        p0 = main.recursive.at((x0, y0))
        m0 = rooms[p0].mundane
        return m0.at((x1, y1))

    # expand
    # let's find exit

    def find_dist_to_exit(start: Point) -> int | None:
        pp(f"[DDA] day12:: entrance found at (0, {y})")
        # try to find shorted path from right side
        visited: set[Point] = set()
        start = (0, y)
        q: deque[tuple[Point, int]] = deque()
        q.append((start, 0))
        while q:
            (pos, steps) = q.popleft()
            if pos in visited:
                continue
            visited.add(pos)
            for n in neighboors(pos):
                if get_at(n) == ".":
                    if n[0] == h_big - 1:
                        pp(f"[DDA] day12:: distance to exit {steps + 1}")
                        return steps + 1
                    q.append((n, steps + 1))
        return None

    min_dist = w_big * h_big + 1
    for y in range(h_big):
        p = (0, y)
        c = get_at(p)
        if c == ".":
            dist_to_exit = find_dist_to_exit(p)
            if dist_to_exit:
                min_dist = min(min_dist, dist_to_exit)

    return min_dist


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 12: Unfathomable Workshop")
assert time_it(p1, "p1", "data/12_sample.txt") == 40
# assert time_it(p1, "p1", "data/12_input.txt") == 38849740800
# assert time_it(p2, "p2", "data/12_sample.txt") == 21 * 16 * 34
# assert time_it(p2, "p2", "data/12_input.txt") == 38849740800
