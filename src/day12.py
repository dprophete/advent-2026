#!/usr/bin/env python

from collections import deque
from dataclasses import dataclass, field
from typing import Literal, cast

type Dir = Literal["N", "S", "W", "E"]

from matrix import *
from utils import pp, pp_day, time_it

oposite_dir: dict[Dir, Dir] = {
    "N": "S",
    "S": "N",
    "W": "E",
    "E": "W",
}

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


@dataclass
class Room:
    name: str
    mundane: Matrix
    recursive: Matrix
    # a dict of shortcuts from one direction to another with the distance
    shortcuts: dict[Dir, dict[Dir, int]] = field(default_factory=dict)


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
    shortcuts: dict[Dir, dict[Dir, int]] = {}

    # we have 4 point
    north = (room.mundane.w // 2, 0)
    south = (room.mundane.w // 2, room.mundane.h - 1)
    west = (0, room.mundane.h // 2)
    east = (room.mundane.w - 1, room.mundane.h // 2)

    dir_map: dict[Point, Dir] = {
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
                        shortcuts.setdefault(dir_map[start], {})[dir_map[end]] = (
                            dist + 1
                        )
                        return
                    q.append((n, dist + 1))

    find_dist(west, north)
    find_dist(west, east)
    find_dist(west, south)

    find_dist(north, east)
    find_dist(north, south)
    # find_dist(north, west)

    find_dist(south, east)
    find_dist(south, north)
    find_dist(south, west)

    find_dist(east, north)
    find_dist(east, west)
    find_dist(east, south)

    print(f"[DDA] day12::shortcuts for {room.name} {shortcuts}")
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
        cache: dict[Point, str] = {}
        cache2: dict[Point, Room] = {}
        pp(f"[DDA] day12:: w_max={w_max:,}, w_big={w_big:,}, max_power={max_power}")

        for room in rooms.values():
            analize_room(room)

        def get_room_at(p: Point) -> Room:
            if p in cache2:
                return cache2[p]

            (x, y) = p
            if x < 0 or x >= w_big or y < 0 or y >= h_big:
                raise ValueError(f"point {p} is out of bounds")

            power = max_power - 1
            w_power, h_power = w_big // w, h_big // h
            current: Room = main
            while power >= 0:
                x0, x = divmod(x, w_power)
                y0, y = divmod(y, h_power)
                p0 = current.recursive.at((x0, y0))
                current = rooms[p0]

                w_power //= w
                h_power //= h
                power -= 1

            cache2[p] = current
            return current

        # def get_at(p: Point) -> str:
        #     if p in cache:
        #         return cache[p]
        #
        #     (x, y) = p
        #     if x < 0 or x >= w_big or y < 0 or y >= h_big:
        #         return main.recursive.border
        #
        #     power = max_power - 1
        #     w_power, h_power = w**power, h**power
        #     current: Room = main
        #     while power > 0:
        #         x0, x = divmod(x, w_power)
        #         y0, y = divmod(y, h_power)
        #         p0 = current.recursive.at((x0, y0))
        #         current = rooms[p0]
        #
        #         w_power //= w
        #         h_power //= h
        #         power -= 1
        #
        #     m0 = current.mundane
        #     c = m0.at((x, y))
        #     cache[p] = c
        #     return c

        def find_dist_to_exit2(start: Point) -> int | None:
            # pp(f"[DDA] day12:: entrance found at (0, {y})")
            # try to find shorted path from right side
            visited: set[tuple[Point, Dir]] = set()
            q: deque[tuple[Point, Dir, int]] = deque()
            q.append((start, "W", 0))
            while q:
                (pos, dir, dist) = q.popleft()
                if (pos, dir) in visited:
                    continue
                visited.add((pos, dir))
                room = get_room_at(pos)
                # print(
                #     f"[DDA] day12:: getting room {room.name} at {pos} coming from {dir} with steps={steps}"
                # )
                # ex: we are in room t, coming from the W
                shortcuts = room.shortcuts.get(dir, {})
                for new_dir, extra_dist in shortcuts.items():
                    # let's map the shortcuts to the new position
                    (x, y) = pos
                    if new_dir == "N":
                        y = y - 1
                    elif new_dir == "S":
                        y = y + 1
                    elif new_dir == "W":
                        x = x - 1
                    elif new_dir == "E":
                        x = x + 1
                        if x == w_big - 1:
                            pp(
                                f"[DDA] day12:: distance to exit for start {start}: {dist + extra_dist + 1}"
                            )
                            return dist + extra_dist + 1

                    q.append(((x, y), oposite_dir[new_dir], dist + extra_dist + 1))

            return None

        # def find_dist_to_exit(start: Point) -> int | None:
        #     # pp(f"[DDA] day12:: entrance found at (0, {y})")
        #     # try to find shorted path from right side
        #     visited: set[Point] = set()
        #     q: deque[tuple[Point, int]] = deque()
        #     q.append((start, 0))
        #     while q:
        #         (pos, steps) = q.popleft()
        #         if pos in visited:
        #             continue
        #         visited.add(pos)
        #         for n in neighboors(pos):
        #             if get_at(n) == ".":
        #                 if n[0] == w_big - 1:
        #                     pp(f"[DDA] day12:: distance to exit {steps + 1}")
        #                     return steps + 1
        #                 q.append((n, steps + 1))
        #     return None
        #
        # min_dist = w_big * h_big + 1
        # y = h // 2
        # i = 0
        # while y < h_big:
        #     if i % 10000 == 0:
        #         pp(f"[DDA] day12:: checking entrance at (0, {y})")
        #     p = (0, y)
        #     dist_to_exit = find_dist_to_exit2(p)
        #     if dist_to_exit:
        #         min_dist = min(min_dist, dist_to_exit)
        #     i += 1
        #     y += h

        min_dist = -1
        # for i in range(h_big):
        #     r = get_room_at((0, i))
        #     print(f"[DDA] day12:: room {r.name} at (0, {i})")

        y = 0
        while y < h_big:
            if y % 10000 == 0:
                pp(f"[DDA] day12:: checking entrance at y = {y:,}")
            # print(
            #     f"[DDA] day12:: --------------------------------------------------------------------------------"
            # )
            p = (0, y)
            dist_to_exit = find_dist_to_exit2(p)
            if dist_to_exit and (min_dist == -1 or min_dist > dist_to_exit):
                min_dist = dist_to_exit
            y += 1

        # for y in range(min(28, h_big)):
        # print("".join([get_at((x, y)) for x in range(min(70, w_big))]))
        return min_dist

    return inner


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 12: Unfathomable Workshop")
# assert time_it(p1, "p1", "data/12_sample.txt") == 40
assert time_it(p1(1), "p1 - 1", "data/12_sample.txt") == 40
assert time_it(p1(9), "p1 - 9", "data/12_sample.txt") == 19472200
