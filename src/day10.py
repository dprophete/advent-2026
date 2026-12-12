#!/usr/bin/env python

from utils import pp_day, time_it
from matrix import *
from math import prod


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------

char_map: dict[str, str] = {
    ".": "·",
}


def parse_content(content: str) -> list[Matrix]:
    regions = content.split("\n\n")

    def create_mx(region: str) -> Matrix:
        mat = [list(line) for line in region.splitlines()]
        w = len(mat[0])
        h = len(mat)
        return Matrix(w, h, mat, char_map)

    return [create_mx(region) for region in regions]


def find_path(region: Matrix, start: Point) -> list[Point]:
    # BFS to find the shortest path from start to any of the targets
    queue: list[tuple[Point, list[Point]]] = [(start, [start])]  # pos, path
    visited: set[Point] = set()
    while queue:
        (current, path) = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        for neighbor in neighboors(current):
            c = region.at(neighbor)
            next = path + [neighbor]
            if c == "S":
                return next
            if c == ".":
                queue.append((neighbor, path + [neighbor]))
    print(f"[DDA] day10:: cant find path from {start}")
    return []


def solve_region(region: Matrix) -> int:
    robots = region.find_all("@")
    count = 0
    for r in robots:
        path = find_path(region, r)
        count += len(path) - 1
    return count


def p1(content: str) -> int:
    regions = parse_content(content)
    return prod([solve_region(region) for region in regions])


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 10: Icy Expanse")
assert time_it(p1, "p1", "data/10_sample.txt") == 48384
assert time_it(p1, "p1", "data/10_input.txt") == 38849740800
