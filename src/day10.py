#!/usr/bin/env python

from math import prod

from matrix import *
from utils import pp, pp_day, time_it
from collections import deque

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------

char_map: dict[str, str] = {
    ".": "·",
}

pp_dir_map: dict[Point, str] = {
    UP: "U",
    DOWN: "D",
    LEFT: "L",
    RIGHT: "R",
}


def parse_content(content: str) -> list[Matrix]:
    regions = content.split("\n\n")

    def create_mx(region: str) -> Matrix:
        mat = [list(line) for line in region.splitlines()]
        w = len(mat[0])
        h = len(mat)
        return Matrix(w, h, mat, char_map)

    return [create_mx(region) for region in regions]


def find_path(region: Matrix, start: Point) -> int:
    print(f"[DDA] day10::find_path2(region, start) {find_path2(region, start)}")
    return len(find_path2(region, start))


def solve_region(region: Matrix) -> int:
    region.pp()
    robots = region.find_all("@")
    count = 0
    for r in robots:
        count += find_path(region, r)
    return count


def p1(content: str) -> int:
    regions = parse_content(content)
    return prod([solve_region(region) for region in regions])


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def find_path2(region: Matrix, start: Point) -> list[Point]:
    # BFS to find the shortest path from start to any of the targets
    queue: deque[tuple[Point, list[Point]]] = deque([(start, [])])  # pos, path
    visited: set[Point] = set()
    while queue:
        (current, path) = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        for neighbor in neighboors(current):
            c = region.at(neighbor)
            if c == "S":
                return path + [neighbor]
            if c == ".":
                queue.append((neighbor, path + [neighbor]))
    return []


def find_multi_path(region: Matrix, starts: list[Point]) -> int:
    # all BFS
    all_bfs: list[set[Point]] = [
        set(find_path2(region, start) + [start]) for start in starts
    ]
    # for idx, bfs in enumerate(all_bfs):
    #     r = region.clone()
    #     for p in bfs:
    #         r.set(p, "X")
    #     r.pp()
    #     print(f"[DDA] day10:: all_bfs[{idx}] = {bfs}")

    # BFS to find the shortest path from start to any of the targets
    queue: deque[tuple[list[Point], str, int]] = deque(
        [(starts, "", 0)]
    )  # [positions], path, distance
    visited: set[tuple[Point, ...]] = set()  # we can't use a list in a set

    for start in starts:
        region.set(start, ".")  # we don't want to block the robots at the start

    # little helper
    def move(pt: Point, dir: Point) -> Point:
        next_pt = add(pt, dir)
        c = region.at(next_pt)
        # we can move if it's empty or a target, otherwise we stay in place
        return next_pt if c == "." or c == "S" else pt

    def nb_on_ideal_path(pts: list[Point]) -> int:
        count = 0
        for idx, pt in enumerate(pts):
            ideal_path = all_bfs[idx]
            if pt in ideal_path:
                count += 1
        return count

    count = 0
    while queue:
        count += 1
        (pts, dirs, dist) = queue.popleft()
        if count % 100000 == 0:
            pp(f"[DDA] day10:: BFS count={count} queue={len(queue)} dist={dist}")
            r = region.clone()
            for pt in pts:
                r.set(pt, "@")
            r.pp()

        pts2 = tuple(pts)
        if pts2 in visited:
            continue
        visited.add(pts2)

        nb_ideal_path_before = nb_on_ideal_path(pts)
        for dir in [UP, RIGHT, DOWN, LEFT]:
            next_pts: list[Point] = [move(pt, dir) for pt in pts]

            if next_pts == pts:
                # we can't move in this direction, let's skip it
                continue

            if all(region.at(pt) == "S" for pt in next_pts):
                # everybody has arrived -> we are done
                pp(
                    f"[DDA] day10:: found path from {starts} -> {dirs + pp_dir_map[dir]} ({dist + 1})"
                )
                return dist + 1

            # nb_ideal_path_after = nb_on_ideal_path(next_pts)

            # let's check if we are getting more or less on the ideal path, if we are getting away from it, let's drop this path
            # --> this doesn't work
            # if nb_ideal_path_after < nb_ideal_path_before:
            #     continue

            # let's check if we have at least one robot on the ideal path, if not, let's drop this path
            # --> this doesn't seem to really drop any path... so really makes no difference
            #     continue
            queue.append((next_pts, dirs + pp_dir_map[dir], dist + 1))

    pp(f"[DDA] day10:: cant find path from {starts}")
    return -1


def solve_region2(region: Matrix) -> int:
    region.pp()
    robots = region.find_all("@")
    return find_multi_path(region, robots)


def p2(content: str) -> int:
    regions = parse_content(content)
    return prod([solve_region2(region) for region in regions])


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 10: Icy Expanse")
# assert time_it(p1, "p1", "data/10_sample.txt") == 48384
# assert time_it(p1, "p1", "data/10_input.txt") == 38849740800
assert time_it(p2, "p2", "data/10_sample.txt") == 21 * 16 * 34
assert time_it(p2, "p2", "data/10_input.txt") == 38849740800

#  so far: 10.47 to get to dist=18
# [10.47s] [DDA] day10:: BFS count=700000 queue=742023 dist=18
