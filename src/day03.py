#!/usr/bin/env python

from utils import pp_day, time_it

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def parse_content(content: str) -> list[str]:
    return [line for line in content.splitlines()]


def p1(content: str) -> int:
    mat = parse_content(content)
    size = len(mat)
    nb_trees = 0
    for x in range(size):
        for y in range(size):
            # found a tree, check if it can be the top left corner of a square
            if mat[y][x] == "#":
                max_w = min(size - x - 1, size - y - 1)
                for w in range(1, max_w + 1):
                    if (
                        mat[y][x + w] == "#"
                        and mat[y + w][x] == "#"
                        and mat[y + w][x + w] == "#"
                    ):
                        nb_trees += 1
    return nb_trees


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def p2(content: str) -> int:
    mat = parse_content(content)
    size = len(mat)

    def at(x: int, y: int) -> str:
        if 0 <= x < size and 0 <= y < size:
            return mat[y][x]
        return ""

    nb_trees = 0
    for x in range(size):
        for y in range(size):
            # found a tree, check if it can be the top left corner of a square
            if at(x, y) == "#":
                max_w = size - x
                max_h = size - y
                for w in range(1, max_w):
                    for h in range(max_h):
                        if (
                            at(x + w, y + h) == "#"
                            and at(x + w - h, y + h + w) == "#"
                            and at(x - h, y + w) == "#"
                        ):
                            nb_trees += 1
    return nb_trees


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 3: Foggy Forest")
assert time_it(p1, "p1", "data/03_sample01.txt") == 1
assert time_it(p1, "p1", "data/03_sample02.txt") == 1
assert time_it(p1, "p1", "data/03_sample03.txt") == 1
assert time_it(p1, "p1", "data/03_sample04.txt") == 1
assert time_it(p1, "p1", "data/03_sample05.txt") == 2
assert time_it(p1, "p1", "data/03_sample06.txt") == 2
assert time_it(p1, "p1", "data/03_sample07.txt") == 2
assert time_it(p1, "p1", "data/03_sample08.txt") == 2
assert time_it(p1, "p1", "data/03_sample09.txt") == 5
assert time_it(p1, "p1", "data/03_sample10.txt") == 30
assert time_it(p1, "p1", "data/03_input.txt") == 329
assert time_it(p2, "p2", "data/03_sample11.txt") == 1
assert time_it(p2, "p2", "data/03_sample12.txt") == 1
assert time_it(p2, "p2", "data/03_sample13.txt") == 1
assert time_it(p2, "p2", "data/03_sample14.txt") == 1
assert time_it(p2, "p2", "data/03_sample15.txt") == 6
assert time_it(p2, "p2", "data/03_sample16.txt") == 6
assert time_it(p2, "p2", "data/03_sample17.txt") == 5
assert time_it(p2, "p2", "data/03_sample18.txt") == 196
assert time_it(p2, "p2", "data/03_input.txt") == 1622
