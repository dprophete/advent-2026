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


def parse_content(content: str) -> list[Matrix[str]]:
    regions = content.split("\n\n")

    def create_mx(region: str) -> Matrix[str]:
        mat = [list(line) for line in region.splitlines()]
        w = len(mat[0])
        h = len(mat)
        return Matrix(w, h, mat, char_map, "%")

    return [create_mx(region) for region in regions]


# BFS to find the shortest path from start to the nearest shelter
def dist_to_shelter(region: Matrix[str], start: Point) -> int:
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


def solve_region(region: Matrix[str]) -> int:
    region.pp()
    robots = region.find_all("@")
    return sum(dist_to_shelter(region, r) for r in robots)


def p1(content: str) -> int:
    regions = parse_content(content)
    return prod([solve_region(region) for region in regions])


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------

type State = tuple[Point, ...]


# BFS to find the shortest path from all points to the nearest shelter
# it's a little easier than normal BFS: we start from all shelters and expand until we reach all points
# so the first time we reach a point is the shortest path to the nearest shelter
def dist_to_shelters(region: Matrix[str]) -> dict[Point, int]:
    shelters = region.find_all("S")
    distances: dict[Point, int] = {s: 0 for s in shelters}
    queue: deque[Point] = deque(shelters)
    while queue:
        pt = queue.popleft()
        dist_to_pt = distances[pt]
        for neighbor in neighboors(pt):
            c = region.at(neighbor)
            if c == "." and neighbor not in distances:
                distances[neighbor] = dist_to_pt + 1
                queue.append(neighbor)
    return distances


# A* search to find the shortest path for all robots to reach a target
def find_multi_path(region: Matrix[str], starts: list[Point]) -> int:
    # we don't want to block the robots at the start
    for pt in starts:
        region.set(pt, ".")

    # compute the distance from each point to the nearest target
    distances: dict[Point, int] = dist_to_shelters(region)

    def max_dist(pts: State) -> int:
        return max(distances[pt] for pt in pts)

    # move point if possible, otherwise stay in place
    def move(pt: Point, dir: Point) -> Point:
        next_pt = add_pt(pt, dir)
        c = region.at(next_pt)
        # we can move if it's empty or a target, otherwise we stay in place
        return next_pt if c == "." or c == "S" else pt

    start_state: State = tuple(starts)
    # heap of (estimate, dist, pts)
    # estimate = dist + max_dist(pts)
    # this works because A* needs the real answer to be AT LEAST the estimate (and will most probably be greater)
    #
    # now the farthest robot needs at least max_dist(pts) more moves to reach a shelter, so the real answer is at least dist + max_dist(pts)
    heap: list[tuple[int, int, State]] = [(max_dist(start_state), 0, start_state)]

    # best distance for each point configuration
    # init to 0 since we reach the starts points in 0 steps
    best: dict[State, int] = {start_state: 0}

    while heap:
        (estimate, dist, pts) = heapq.heappop(heap)

        if dist > best[pts]:
            continue

        if estimate == dist:
            pp(f"[DDA] day10:: solution dist={dist}")
            return dist

        for dir in [UP, RIGHT, DOWN, LEFT]:
            next_pts: State = tuple(move(pt, dir) for pt in pts)

            if next_pts == pts:
                # we can't move in this direction, let's skip it
                continue

            next_dist = dist + 1
            if next_dist < best.get(next_pts, float("inf")):
                best[next_pts] = next_dist
                heapq.heappush(
                    heap, (next_dist + max_dist(next_pts), next_dist, next_pts)
                )

    return -1


def solve_region2(region: Matrix[str]) -> int:
    region.pp()
    robots = region.find_all("@")
    return find_multi_path(region, robots)


def p2(content: str) -> int:
    regions = parse_content(content)
    return prod(solve_region2(region) for region in regions)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 10: Icy Expanse")
assert time_it(p1, "data/10_sample.txt") == 48384
assert time_it(p1, "data/10_input.txt") == 38849740800
assert time_it(p2, "data/10_sample.txt") == 21 * 16 * 34
assert time_it(p2, "data/10_input.txt") == 735112300
