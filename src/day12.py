#!/usr/bin/env python

from collections import deque
from dataclasses import dataclass, field
from typing import Literal

from matrix import *
from utils import pp_day, time_it

type Side = Literal["N", "S", "W", "E"]

oposite_side: dict[Side, Side] = {
    "N": "S",
    "S": "N",
    "W": "E",
    "E": "W",
}

delta: dict[Side, Point] = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


@dataclass
class Room:
    name: str
    mundane: Matrix
    recursive: Matrix
    shortcuts: dict[int, dict[Side, dict[Side, int]]] = field(default_factory=dict)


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


def p1(max_power: int):
    def inner(content: str) -> int:
        rooms = parse_content(content)
        main = rooms["T"]
        w = main.recursive.w
        h = main.recursive.h

        # we have 4 point
        north = (w // 2, 0)
        south = (w // 2, h - 1)
        west = (0, h // 2)
        east = (w - 1, h // 2)

        side_map: dict[Point, Side] = {
            north: "N",
            south: "S",
            west: "W",
            east: "E",
        }

        def analize_room(room: Room, level: int):
            shortcuts: dict[Side, dict[Side, int]] = {
                "N": {},
                "S": {},
                "W": {},
                "E": {},
            }

            def find_dist_mundane(start: Point, end: Point):
                side_start = side_map[start]
                side_end = side_map[end]
                visitet: set[Point] = set()
                q: deque[tuple[Point, int]] = deque()
                q.append((start, 1))
                while q:
                    (pos, dist) = q.popleft()
                    if pos in visitet:
                        continue
                    visitet.add(pos)
                    for n in neighboors(pos):
                        if room.mundane.at(n) == ".":
                            if n == end:
                                shortcuts[side_start][side_end] = dist + 1
                                return
                            q.append((n, dist + 1))

            def find_dist_recursive(start: Point, end: Point):
                side_start = side_map[start]
                side_end = side_map[end]
                visited: set[Point] = set()
                q: deque[tuple[int, Point, Side]] = deque([(0, start, side_start)])
                while q:
                    (dist, pos, side) = q.popleft()
                    if (pos) in visited:
                        continue
                    visited.add(pos)
                    (x, y) = pos
                    parent = rooms[room.recursive.at(pos)]
                    shortcuts_ = parent.shortcuts[level - 1][side]
                    for new_side, extra_dist in shortcuts_.items():
                        new_dist = dist + extra_dist
                        delta_ = delta[new_side]
                        new_x = x + delta_[0]
                        new_y = y + delta_[1]
                        new_pos = (new_x, new_y)
                        if pos == end and new_side == side_end:
                            shortcuts[side_start][side_end] = new_dist
                            return
                        if (new_x >= w) or (new_x < 0) or (new_y >= h) or (new_y < 0):
                            continue
                        q.append((new_dist, new_pos, oposite_side[new_side]))

            find_dist = find_dist_mundane if (level == 0) else find_dist_recursive

            find_dist(west, north)
            find_dist(west, east)
            find_dist(west, south)

            find_dist(north, east)
            find_dist(north, south)
            find_dist(north, west)

            find_dist(south, east)
            find_dist(south, north)
            find_dist(south, west)

            find_dist(east, north)
            find_dist(east, west)
            find_dist(east, south)

            room.shortcuts[level] = shortcuts

        for i in range(max_power + 1):
            for room in rooms.values():
                analize_room(room, i)

        return main.shortcuts[max_power]["W"]["E"] - 1

    return inner


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 12: Unfathomable Workshop")
assert time_it(p1(0), "p1 - 0", "data/12_sample.txt") == 6
assert time_it(p1(1), "p1 - 1", "data/12_sample.txt") == 40
assert time_it(p1(2), "p1 - 2", "data/12_sample.txt") == 222
assert time_it(p1(3), "p1 - 3", "data/12_sample.txt") == 1168
assert time_it(p1(4), "p1 - 4", "data/12_sample.txt") == 6006
assert time_it(p1(5), "p1 - 5", "data/12_sample.txt") == 30520
assert time_it(p1(6), "p1 - 6", "data/12_sample.txt") == 154062
assert time_it(p1(9), "p1 - 9", "data/12_sample.txt") == 19472200

assert time_it(p1(1), "p1 - 1", "data/12_input.txt") == 1250
assert time_it(p1(2), "p1 - 2", "data/12_input.txt") == 38514
assert time_it(p1(3), "p1 - 3", "data/12_input.txt") == 1176548
assert time_it(p1(9), "p1 - 9", "data/12_input.txt") == 955035694227354
