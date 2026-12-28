#!/usr/bin/env python

from collections import deque
from dataclasses import dataclass, field
from functools import cache
import heapq
from typing import Literal, cast

type Side = Literal["N", "S", "W", "E"]

from matrix import *
from utils import pp, pp_day, time_it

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
    # a dict of shortcuts from one side to another with the distance
    shortcuts: dict[Side, dict[Side, int]] = field(default_factory=dict)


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


def analize_room(room: Room):
    shortcuts: dict[Side, dict[Side, int]] = {}

    # we have 4 point
    north = (room.mundane.w // 2, 0)
    south = (room.mundane.w // 2, room.mundane.h - 1)
    west = (0, room.mundane.h // 2)
    east = (room.mundane.w - 1, room.mundane.h // 2)

    side_map: dict[Point, Side] = {
        north: "N",
        south: "S",
        west: "W",
        east: "E",
    }

    def find_dist(start: Point, end: Point):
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
                        shortcuts.setdefault(side_map[start], {})[side_map[end]] = (
                            dist + 1
                        )
                        return
                    q.append((n, dist + 1))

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

    # pp(f"[DDA] day12::shortcuts for {room.name} {shortcuts}")
    room.shortcuts = shortcuts


def p1(max_power: int):
    def inner(content: str) -> int:
        rooms = parse_content(content)
        main = rooms["T"]
        w = main.recursive.w
        h = main.recursive.h
        w_big = cast(int, w**max_power)
        h_big = cast(int, h**max_power)
        w_max = w_big * w
        h_max = h_big * h
        pp(
            f"[DDA] day12:: w_max={w_max:,}, w_big={w_big:,}, max_power={max_power}, max_dist={w_max * h_max}"
        )

        for room in rooms.values():
            analize_room(room)

        @cache
        def get_room_at(level: int, x: int, y: int) -> Room:
            if level == 0:
                return main
            parent = get_room_at(level - 1, x // w, y // h)
            return rooms[parent.recursive.at((x % w, y % h))]

        def find_dist_to_exit2(start: Point) -> int:
            # pp(f"[DDA] day12:: entrance found at (0, {y})")
            # try to find shorted path from right side
            visited: set[Point] = set()
            q: deque[tuple[int, Point, Side]] = deque([(0, start, "W")])
            while q:
                (dist, pos, side) = q.popleft()
                if (pos) in visited:
                    continue
                visited.add(pos)
                (x, y) = pos
                room = get_room_at(max_power, x, y)
                shortcuts = room.shortcuts.get(side, {})
                for new_side, extra_dist in shortcuts.items():
                    new_dist = dist + extra_dist
                    delta_ = delta[new_side]
                    new_x = x + delta_[0]
                    new_y = y + delta_[1]
                    if new_x == w_big and new_side == "E":
                        return new_dist - 1
                    if (new_x > w_big) or (new_x < 0) or (new_y > h_big) or (new_y < 0):
                        continue
                    q.append((new_dist, (new_x, new_y), oposite_side[new_side]))

            return -1

        # we start in the center
        dist_to_exit = find_dist_to_exit2((0, h_big // 2))
        return dist_to_exit

    return inner


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 12: Unfathomable Workshop")
# assert time_it(p1(0), "p1 - 0", "data/12_sample.txt") == 6
assert time_it(p1(1), "p1 - 1", "data/12_sample.txt") == 40
assert time_it(p1(2), "p1 - 2", "data/12_sample.txt") == 222
assert time_it(p1(3), "p1 - 3", "data/12_sample.txt") == 1168
assert time_it(p1(4), "p1 - 4", "data/12_sample.txt") == 6006
assert time_it(p1(5), "p1 - 5", "data/12_sample.txt") == 30520
assert time_it(p1(6), "p1 - 6", "data/12_sample.txt") == 154062
assert time_it(p1(9), "p1 - 9", "data/12_sample.txt") == 19472200

assert time_it(p1(1), "p1 - 1", "data/12_input.txt") == 1250
assert time_it(p1(2), "p1 - 2", "data/12_input.txt") == 38514
# assert time_it(p1(3), "p1 - 3", "data/12_input.txt") == 1176548
