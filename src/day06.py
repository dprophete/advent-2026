#!/usr/bin/env python

from collections import defaultdict
from math import sqrt

from matrix import Point
from utils import pp_day, time_it

PosMap = dict[int, Point]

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


def compute_positions(conns: defaultdict[int, set[int]]) -> PosMap:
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

    coners = [conn for conn in conns if len(conns[conn]) == 2]
    edges = [conn for conn in conns if len(conns[conn]) == 3]

    placed: set[int] = set()
    pos: dict[int, tuple[int, int]] = {}  # dict: node -> (x, y)
    matrix: dict[tuple[int, int], int] = {}  # dict: (x, y) -> node

    def place_node(node: int, x: int, y: int):
        pos[node] = (x, y)
        matrix[(x, y)] = node
        placed.add(node)

    # let's pick a corner (we'll assume it's (0, 0))
    top_left = coners[0]  # pick a corner node
    place_node(top_left, 0, 0)

    # let's pick a direction (we'll assume it's right)
    right_side = next(iter(conns[top_left]))
    place_node(right_side, 1, 0)
    edges.remove(right_side)

    # top line
    edges_and_corners = set(edges + coners) - {top_left}
    for x in range(2, size):
        # let's keep finding the next node to the right
        nx_node = [node for node in edges_and_corners if right_side in conns[node]]
        right_side = nx_node[0]
        place_node(right_side, x, 0)
        edges_and_corners.remove(right_side)

    # now figure out the rest of the grid
    for y in range(1, size):
        for x in range(size):
            above = matrix[(x, y - 1)]
            nd = next(iter(conns[above] - placed))
            place_node(nd, x, y)

    return pos


def flip_pos_x(pos: PosMap) -> PosMap:
    size = int(sqrt(len(pos)))
    flipped: dict[int, tuple[int, int]] = {}
    for node, (x, y) in pos.items():
        flipped[node] = (size - 1 - x, y)
    return flipped


def flip_pos_y(pos: PosMap) -> PosMap:
    size = int(sqrt(len(pos)))
    flipped: dict[int, tuple[int, int]] = {}
    for node, (x, y) in pos.items():
        flipped[node] = (x, size - 1 - y)
    return flipped


def rot_pos_90(pos: PosMap) -> PosMap:
    size = int(sqrt(len(pos)))
    rotated: PosMap = {}
    for node, (x, y) in pos.items():
        rotated[node] = (size - 1 - y, x)
    return rotated


def all_rots(pos: PosMap) -> list[PosMap]:
    rot1 = rot_pos_90(pos)
    rot2 = rot_pos_90(rot1)
    rot3 = rot_pos_90(rot2)
    return [pos, rot1, rot2, rot3]


def translate_pos(pos: PosMap, dx: int, dy: int) -> PosMap:
    translated: PosMap = {}
    for node, (x, y) in pos.items():
        translated[node] = (x + dx, y + dy)
    return translated


def p2(content: str) -> Point:
    conns = parse_content(content)
    pos = compute_positions(conns)

    flip_x = flip_pos_x(pos)
    flip_y = flip_pos_y(pos)
    candidates = all_rots(pos) + all_rots(flip_x) + all_rots(flip_y)

    exp_p1 = (47, 30)
    exp_p2 = (29, 59)
    exp_p3 = (56, 35)

    for candidate in candidates:
        p1 = candidate[1]
        dx = exp_p1[0] - p1[0]
        dy = exp_p1[1] - p1[1]
        translated = translate_pos(candidate, dx, dy)
        if translated[2] == exp_p2 and translated[3] == exp_p3:
            return translated[2026]
    raise RuntimeError("can't find proper candidate")


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 6: Obscured Airfield")
assert time_it(p1, "p1", "data/06_sample.txt") == 6
assert time_it(p1, "p1", "data/06_input.txt") == 1352
assert time_it(p2, "p2", "data/06_input.txt") == (34, 55)
