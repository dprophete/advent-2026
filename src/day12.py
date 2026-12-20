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

    def get_at(p: Point) -> str:
        w = main.recursive.w
        h = main.recursive.h

        (x, y) = p
        x0, x1 = divmod(x, w)
        y0, y1 = divmod(y, h)

        p0 = main.recursive.at((x0, y0))
        m0 = rooms[p0].mundane
        return m0.at((x1, y1))

    # expand
    for y in range(25):
        print("".join([get_at((x, y)) for x in range(25)]))
    return 10


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 12: Unfathomable Workshop")
assert time_it(p1, "p1", "data/12_sample.txt") == 48384
assert time_it(p1, "p1", "data/12_input.txt") == 38849740800
# assert time_it(p2, "p2", "data/12_sample.txt") == 21 * 16 * 34
# assert time_it(p2, "p2", "data/12_input.txt") == 38849740800
