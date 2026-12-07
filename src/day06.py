#!/usr/bin/env python

from collections import defaultdict
from math import sqrt

from utils import pp_day, time_it

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def parse_content(content: str) -> defaultdict[int, set[int]]:
    conns: defaultdict[int, set[int]] = defaultdict(set)
    for line in content.splitlines():
        main, rest = line.split("-")
        main = int(main)
        others = [int(other) for other in rest.split(",")]
        for other in others:
            conns[main].add(other)
            conns[other].add(main)
    return conns


def p1(content: str) -> int:
    conns = parse_content(content)
    size = int(sqrt(len(conns)))

    # 1--2--3--4--5
    # |  |  |  |  |
    # 6--7--8--9--10
    # |  |  |  |  |
    # 11-12-13-14-15
    # |  |  |  |  |
    # 16-17-18-19-20
    # |  |  |  |  |
    # 21-22-23-24-25
    #
    # ex:
    # current = 7
    # -> ca = 12, cb = 8
    # -> next_diagonal = 13

    coners = [conn for conn in conns if len(conns[conn]) == 2]
    current = coners[0]  # pick a corner node
    previous2: set[int] = set()
    # we are going to 'walk' the diagonal half of the grid
    i = 0
    while i < size // 2:
        i += 1
        others_conns = conns[current] - previous2
        ca, cb = others_conns  # get the two connections
        # ca and cb should only have one connection in common (the current node and the next diagonal node)
        (next_diagonal,) = (conns[ca] & conns[cb]) - {current}
        previous2 = others_conns
        current = next_diagonal

    return current


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------

# I drew the grid using 'dot' from graphviz
# then I used ai to convert this graphviz into a csv file, and opened it in excel
# after that it was easy to local the nodes

# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 6: Obscured Airfield")
assert time_it(p1, "p1", "data/06_sample.txt") == 6
assert time_it(p1, "p1", "data/06_input.txt") == 1352
# assert time_it(p2, "p2", "data/06_sample.txt") == 35332647
# assert time_it(p2, "p2", "data/06_input.txt") == 41088027
