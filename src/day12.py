#!/usr/bin/env python

from collections import deque
from dataclasses import dataclass, field
from functools import cache
import heapq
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

delta: dict[Dir, Point] = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}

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
    # find_dist(south, west)

    # find_dist(east, north)
    # find_dist(east, west)
    # find_dist(east, south)

    # pp(f"[DDA] day12::shortcuts for {room.name} {shortcuts}")
    room.shortcuts = shortcuts


def p1_basic(max_power: int):
    def inner(content: str) -> int:
        rooms = parse_content(content)
        main = rooms["T"]
        w = main.recursive.w
        h = main.recursive.h
        w_big = cast(int, w**max_power)
        h_big = cast(int, h**max_power)
        w_max = w_big * w
        h_max = h_big * h
        # pp(f"[DDA] day12:: w_max={w_max:,}, w_big={w_big:,}, max_power={max_power}")

        @cache
        def get_at(p: Point) -> str:
            (x, y) = p
            if x < 0 or x >= w_max or y < 0 or y >= h_max:
                return main.recursive.border

            power = max_power
            w_power, h_power = w_big, h_big
            current: Room = main
            while power > 0:
                x0, x = divmod(x, w_power)
                y0, y = divmod(y, h_power)
                p0 = current.recursive.at((x0, y0))
                current = rooms[p0]

                w_power //= w
                h_power //= h
                power -= 1

            return current.mundane.at((x, y))

        def find_dist_to_exit(start: Point) -> int | None:
            # pp(f"[DDA] day12:: entrance found at (0, {y})")
            # try to find shorted path from right side
            visited: set[Point] = set()
            q: deque[tuple[Point, int]] = deque()
            q.append((start, 0))
            while q:
                (pos, dist) = q.popleft()
                if pos in visited:
                    continue
                visited.add(pos)
                new_dist = dist + 1
                for n in neighboors(pos):
                    if get_at(n) == ".":
                        if n[0] == w_max - 1:
                            pp(f"[DDA] day12:: exit for start {start}: {new_dist}")
                            return new_dist
                        q.append((n, new_dist))
            return None

        min_dist = -1
        y = h // 2
        i = 0
        while y < h_max:
            # if i % 10000 == 0:
            #     pp(f"[DDA] day12:: checking entrance at y = {y:,}")
            p = (0, y)
            dist_to_exit = find_dist_to_exit(p)
            if dist_to_exit and (min_dist == -1 or min_dist > dist_to_exit):
                min_dist = dist_to_exit
            i += 1
            y += h

        return min_dist

    return inner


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
        # cache: dict[Point, Room] = {}
        pp(f"[DDA] day12:: w_max={w_max:,}, w_big={w_big:,}, max_power={max_power}")

        for room in rooms.values():
            analize_room(room)

        @cache
        def get_room_at(level: int, x: int, y: int) -> Room:
            if level == 0:
                return main
            parent = get_room_at(level - 1, x // w, y // h)
            return rooms[parent.recursive.at((x % w, y % h))]

        # def get_room_at(p: Point) -> Room:
        #     if p in cache:
        #         return cache[p]
        #
        #     (x, y) = p
        #     if x < 0 or x >= w_big or y < 0 or y >= h_big:
        #         raise ValueError(f"point {p} is out of bounds")
        #
        #     power = max_power - 1
        #     w_power, h_power = w_big // w, h_big // h
        #     current: Room = main
        #     while power >= 0:
        #         x0, x = divmod(x, w_power)
        #         y0, y = divmod(y, h_power)
        #         p0 = current.recursive.at((x0, y0))
        #         current = rooms[p0]
        #
        #         w_power //= w
        #         h_power //= h
        #         power -= 1
        #
        #     cache[p] = current
        #     return current

        def find_dist_to_exit2(start: Point, min_dist: int) -> int | None:
            # pp(f"[DDA] day12:: entrance found at (0, {y})")
            # try to find shorted path from right side
            visited: set[tuple[Point, Dir]] = set()
            # q: deque[tuple[Point, Dir, int, list[tuple[str, int]]]] = deque()
            q: list[tuple[int, Point, Dir]] = []
            # q.append((start, "W", 0, []))
            q.append((0, start, "W"))
            best = min_dist
            while q:
                (dist, pos, dir) = heapq.heappop(q)
                if dist >= best:
                    break
                # (pos, dir, dist, path) = q.popleft()
                if (pos, dir) in visited:
                    continue
                visited.add((pos, dir))
                (x, y) = pos
                room = get_room_at(max_power, x, y)
                # print(
                #     f"[DDA] day12:: getting room {room.name} at {pos} coming from {dir} with steps={steps}"
                # )
                # ex: we are in room t, coming from the W
                shortcuts = room.shortcuts.get(dir, {})
                for new_dir, extra_dist in shortcuts.items():
                    # new_path = path + [(room.name, extra_dist)]
                    # let's map the shortcuts to the new position
                    new_dist = dist + extra_dist
                    new_pos = add(pos, delta[new_dir])
                    if new_pos[0] == w_big and new_dir == "E":
                        best = min(best, new_dist - 1)
                        # print(f"[DDA] day12:: path {new_path}")
                        # return new_dist - 1
                        continue
                    if new_dist >= best:
                        continue

                    # pp(f"[DDA] day12:: adding {new_dist} for room {room.name}")
                    heapq.heappush(
                        q,
                        (
                            new_dist,
                            new_pos,
                            oposite_dir[new_dir],
                            # path + [(room.name, extra_dist)],
                        ),
                    )

            if best < min_dist:
                pp(f"[DDA] day12:: exit for start {start}: {best}")
                return best
            else:
                return None

        min_dist = w_max * h_max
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
            dist_to_exit = find_dist_to_exit2(p, min_dist)
            if dist_to_exit != None:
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
# assert time_it(p1_basic(1), "p1_basic - 1", "data/12_sample.txt") == 40
# assert time_it(p1_basic(2), "p1_basic - 2", "data/12_sample.txt") == 222
# assert time_it(p1_basic(3), "p1_basic - 3", "data/12_sample.txt") == 1168
# assert time_it(p1_basic(4), "p1_basic - 4", "data/12_sample.txt") == 6006
#
assert time_it(p1(1), "p1 - 1", "data/12_sample.txt") == 40
assert time_it(p1(2), "p1 - 2", "data/12_sample.txt") == 222
assert time_it(p1(3), "p1 - 3", "data/12_sample.txt") == 1168
assert time_it(p1(4), "p1 - 4", "data/12_sample.txt") == 6006
assert time_it(p1(9), "p1 - 9", "data/12_sample.txt") == 19472200

# assert time_it(p1(9), "p1 - 9", "data/12_input.txt") == 19472200
