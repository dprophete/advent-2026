#!/usr/bin/env python

from collections import deque

from matrix import *
from utils import pp, pp_day, time_it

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
    max_power: int = 3
    w_big = w**max_power
    h_big = h**max_power
    cache: dict[Point, str] = {}
    pp(f"[DDA] day12:: w_big={w_big:,}, h_big={h_big:,}, max_power={max_power}")

    def get_at(p: Point) -> str:
        if p in cache:
            return cache[p]

        (x, y) = p
        if x < 0 or x >= w_big or y < 0 or y >= h_big:
            return main.recursive.border

        power = max_power - 1
        w_power, h_power = w**power, h**power
        current: Room = main
        while power > 0:
            x0, x = divmod(x, w_power)
            y0, y = divmod(y, h_power)
            p0 = current.recursive.at((x0, y0))
            current = rooms[p0]

            w_power //= w
            h_power //= h
            power -= 1

        m0 = current.mundane
        c = m0.at((x, y))
        cache[p] = c
        return c

    def find_dist_to_exit(start: Point) -> int | None:
        # pp(f"[DDA] day12:: entrance found at (0, {y})")
        # try to find shorted path from right side
        visited: set[Point] = set()
        q: deque[tuple[Point, int]] = deque()
        q.append((start, 0))
        while q:
            (pos, steps) = q.popleft()
            if pos in visited:
                continue
            visited.add(pos)
            for n in neighboors(pos):
                if get_at(n) == ".":
                    if n[0] == w_big - 1:
                        pp(f"[DDA] day12:: distance to exit {steps + 1}")
                        return steps + 1
                    q.append((n, steps + 1))
        return None

    min_dist = w_big * h_big + 1
    y = h // 2
    i = 0
    while y < h_big:
        if i % 10000 == 0:
            pp(f"[DDA] day12:: checking entrance at (0, {y})")
        p = (0, y)
        dist_to_exit = find_dist_to_exit(p)
        if dist_to_exit:
            min_dist = min(min_dist, dist_to_exit)
        i += 1
        y += h

    # for y in range(min(28, h_big)):
    # print("".join([get_at((x, y)) for x in range(min(70, w_big))]))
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
