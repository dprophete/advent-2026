#!/usr/bin/env python

import heapq
from collections import deque
from math import prod

from matrix import *
from utils import pp, pp_day, time_it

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


# BFS to find the shortest path from start to any of the targets
def find_dist(region: Matrix, start: Point) -> int:
    queue: deque[tuple[Point, int]] = deque([(start, 0)])  # pos, path
    visited: set[Point] = set()
    while queue:
        (current, dist) = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        for neighbor in neighboors(current):
            c = region.at(neighbor)
            if c == "S":
                return dist + 1
            if c == ".":
                queue.append((neighbor, dist + 1))
    return -1


# A* search to find the shortest path for all robots to reach a target
def find_multi_path(region: Matrix, starts: list[Point]) -> int:
    # we don't want to block the robots at the start
    for start in starts:
        region.set(start, ".")

    # compute the distance from each point to the nearest target
    # slow, but it's ok since it's only done once
    distances: dict[Point, int] = {}
    for x in range(region.w):
        for y in range(region.h):
            p = (x, y)
            c = region.at(p)
            if c == "S":
                distances[p] = 0
            elif c == ".":
                distances[p] = find_dist(region, p)

    def max_dist(pts: list[Point]) -> int:
        return max(distances[pt] for pt in pts)

    # move point if possible, otherwise stay in place
    def move(pt: Point, dir: Point) -> Point:
        next_pt = add(pt, dir)
        c = region.at(next_pt)
        # we can move if it's empty or a target, otherwise we stay in place
        return next_pt if c == "." or c == "S" else pt

    # heap of (f, dist, pts) where f = dist + max_dist(pts)
    heap: list[tuple[int, int, list[Point]]] = [(max_dist(starts), 0, starts)]

    worst = region.w * region.h * len(starts)
    # best distance for each point configuration
    # init to 0 since we reach the starts points in 0 steps
    best: dict[tuple[Point, ...], int] = {tuple(starts): 0}
    while heap:
        (f, dist, pts) = heapq.heappop(heap)

        pts2 = tuple(pts)
        if dist > best[pts2]:
            continue

        if f == dist:
            pp(f"[DDA] day10:: solution dist={dist}")
            return dist

        for dir in [UP, RIGHT, DOWN, LEFT]:
            next_pts: list[Point] = [move(pt, dir) for pt in pts]

            if next_pts == pts:
                # we can't move in this direction, let's skip it
                continue

            next_pts2 = tuple(next_pts)
            ranking = max_dist(next_pts)
            next_dist = dist + 1
            if next_dist < best.get(next_pts2, worst):
                best[next_pts2] = next_dist
                heapq.heappush(heap, (next_dist + ranking, next_dist, next_pts))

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
assert time_it(p2, "p2", "data/10_input.txt") == 735112300
