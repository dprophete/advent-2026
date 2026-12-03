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
# assert time_it(p2, "p2", "data/02_sample4.txt") == 32
# assert time_it(p2, "p2", "data/02_sample5.txt") == 33
# assert time_it(p2, "p2", "data/02_sample6.txt") == 55
# assert time_it(p2, "p2", "data/02_sample7.txt") == 103
# assert time_it(p2, "p2", "data/02_input.txt") == 6031
