#!/usr/bin/env python

from matrix import *
from utils import pp_day, time_it

char_map: dict[str, str] = {
    ".": "·",
    "|": "│",
    "-": "─",
    "F": "╭",
    "7": "╮",
    "L": "╰",
    "J": "╯",
    "#": "■",
    "X": "X",
}


intial_dir_map: dict[str, Point] = {
    "F": RIGHT,
    "7": LEFT,
    "L": RIGHT,
    "J": LEFT,
    "|": DOWN,
    "-": RIGHT,
}

other_dir_map: dict[str, Point] = {
    "F": DOWN,
    "7": DOWN,
    "L": UP,
    "J": UP,
    "|": UP,
    "-": LEFT,
}

cost_map: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
    "#": 0,
    ".": 0,
}


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def connect_right(c: str) -> bool:
    return c in ["J", "7", "-"]


def connect_left(c: str) -> bool:
    return c in ["F", "L", "-"]


def connect_down(c: str) -> bool:
    return c in ["J", "L", "|"]


def connect_up(c: str) -> bool:
    return c in ["F", "7", "|"]


def could_connect_right(c: str) -> bool:
    return c == "." or connect_right(c)


def could_connect_left(c: str) -> bool:
    return c == "." or connect_left(c)


def could_connect_down(c: str) -> bool:
    return c == "." or connect_down(c)


def could_connect_up(c: str) -> bool:
    return c == "." or connect_up(c)


def parse_content(content: str) -> Matrix[str]:
    mat = [list(line) for line in content.splitlines()]
    size = len(mat)
    return Matrix(size, size, mat, char_map, "%")


def guess_cell(mat: Matrix[str], pos: Point) -> str:
    cell = mat.at(pos)
    if cell != ".":
        return cell

    # see if we can connect 2 corner shapes
    (up, left, right, down) = mat.neighboors(pos)

    cr = connect_right(right)
    ccr = could_connect_right(right)
    cl = connect_left(left)
    ccl = could_connect_left(left)
    cu = connect_up(up)
    ccu = could_connect_up(up)
    cd = connect_down(down)
    ccd = could_connect_down(down)

    if cr and cl:
        return "-"
    if cd and cu:
        return "|"

    # if we have more than 2 dots, we don't know what to do
    if len([c for c in [up, left, right, down] if c == "."]) > 2:
        return cell

    if not ccl and not ccr and ccu and ccd:
        return "|"
    if not ccu and not ccd and ccl and ccr:
        return "-"

    # F 7
    #
    # L J

    # see if we already have one connection
    if cr:
        if cd:
            return "F"
        if ccd and not ccu and not ccl:
            return "F"
        if cu:
            return "L"
        if ccu and not ccd and not ccl:
            return "L"
        if ccl and not ccu and not ccd:
            return "-"
        return cell

    if cl:
        if cd:
            return "7"
        if ccd and not ccu and not ccr:
            return "7"
        if cu:
            return "J"
        if ccu and not ccd and not ccr:
            return "J"
        if ccr and not ccu and not ccd:
            return "-"
        return cell

    if cd:
        if cr:
            return "F"
        if ccr and not ccl and not ccu:
            return "F"
        if cl:
            return "7"
        if ccl and not ccr and not ccu:
            return "7"
        if ccu and not ccl and not ccr:
            return "|"
        return cell

    if cu:
        if cr:
            return "L"
        if ccr and not ccl and not ccd:
            return "L"
        if cl:
            return "J"
        if ccl and not ccr and not ccd:
            return "J"
        if ccd and not ccl and not ccr:
            return "|"
        return cell

    # no existing connections on the 4 sides, we can only connect 2 corners
    if ccl and ccu:
        return "J"
    if ccl and ccd:
        return "7"
    if ccr and ccu:
        return "L"
    if ccr and ccd:
        return "F"

    return cell


def optimize(mat: Matrix[str]) -> Matrix[str]:
    changed = True
    while changed:
        changed = False
        for x in range(mat.w):
            for y in range(mat.h):
                p = (x, y)
                c = guess_cell(mat, p)
                if c != mat.at(p):
                    changed = True
                    mat.set(p, c)

    return mat


def compute_cost(mat: Matrix[str]) -> int:
    cost = 0
    for x in range(mat.w):
        for y in range(mat.h):
            p = (x, y)
            c = mat.at(p)
            pos_factor = 1 + y + x * 1000
            cost += cost_map[c] * pos_factor
    return cost


def p1(content: str) -> int:
    mat = parse_content(content)
    mat = optimize(mat)
    return compute_cost(mat)


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def get_candidates(mat: Matrix[str], pos: Point) -> list[str]:
    # see if we can connect 2 corner shapes
    (up, left, right, down) = mat.neighboors(pos)

    cr = connect_right(right)
    ccr = could_connect_right(right)
    cl = connect_left(left)
    ccl = could_connect_left(left)
    cu = connect_up(up)
    ccu = could_connect_up(up)
    cd = connect_down(down)
    ccd = could_connect_down(down)

    # we will slwoly eliminate candidates
    c_map = {
        "|": True,
        "-": True,
        "F": True,
        "7": True,
        "L": True,
        "J": True,
    }

    if not ccu:
        c_map["J"] = False
        c_map["L"] = False
        c_map["|"] = False
    if not ccd:
        c_map["F"] = False
        c_map["7"] = False
        c_map["|"] = False
    if not ccr:
        c_map["F"] = False
        c_map["L"] = False
        c_map["-"] = False
    if not ccl:
        c_map["7"] = False
        c_map["J"] = False
        c_map["-"] = False

    if cu:
        c_map["F"] = False
        c_map["7"] = False
        c_map["-"] = False
    if cd:
        c_map["J"] = False
        c_map["L"] = False
        c_map["-"] = False
    if cl:
        c_map["F"] = False
        c_map["L"] = False
        c_map["|"] = False
    if cr:
        c_map["7"] = False
        c_map["J"] = False
        c_map["|"] = False

    return [c for c, v in c_map.items() if v]


def next_dir(dir: Point, c: str) -> Point:
    if dir == RIGHT:
        if c == "7":
            return DOWN
        if c == "J":
            return UP
        if c == "-":
            return RIGHT

    if dir == LEFT:
        if c == "L":
            return UP
        if c == "F":
            return DOWN
        if c == "-":
            return LEFT

    if dir == UP:
        if c == "F":
            return RIGHT
        if c == "7":
            return LEFT
        if c == "|":
            return UP

    if dir == DOWN:
        if c == "L":
            return RIGHT
        if c == "J":
            return LEFT
        if c == "|":
            return DOWN

    raise ValueError()


def find_loop_length(mat: Matrix[str]) -> int:
    # this is tricky because the loop could technically start anywhere, so we need to find a starting point
    visited: set[Point] = set()

    for x in range(mat.w):
        for y in range(mat.h):
            # we are string to find a starting point
            start = (x, y)
            if start in visited:
                continue
            c_start = mat.at(start)
            if c_start == "." or c_start == "#":
                continue
            visited.add(start)

            # walk the path one way, then the other
            path_length = follow_path(mat, start, intial_dir_map[c_start], visited)
            if path_length != None:
                return path_length
            path_length = follow_path(mat, start, other_dir_map[c_start], visited)
            if path_length != None:
                return path_length

    return 0


def follow_path(
    mat: Matrix[str], start: Point, dir: Point, visited: set[Point]
) -> int | None:
    # walk the path until we reach a cell we already visited (returns the path length),
    try:
        pos = start
        path_length = 0
        while True:
            path_length += 1
            pos = add_pt(pos, dir)
            if pos in visited:
                return path_length
            visited.add(pos)
            dir = next_dir(dir, mat.at(pos))
    except ValueError:
        return None


def find_max_loop_length(mat: Matrix[str]) -> int:
    # every cell that is not a '#' must be part of the loop
    return len([c for row in mat.mat for c in row if c != "#"])


def find_first_dot(mat: Matrix[str]) -> Point | None:
    for x in range(mat.w):
        for y in range(mat.h):
            if mat.at((x, y)) == ".":
                return (x, y)
    return None


def do_it(mat: Matrix[str]) -> Matrix[str]:
    max_loop_length: int = find_max_loop_length(mat)

    queue = [mat]
    while len(queue) > 0:
        mat = queue.pop()
        mat = optimize(mat)

        loop_length = find_loop_length(mat)
        if loop_length == max_loop_length:
            # we found a solution
            return mat
        if loop_length > 0:
            # there is a loop, but it is not the max length, we are in a dead end
            continue

        p = find_first_dot(mat)
        if p != None:
            for c in get_candidates(mat, p):
                new_mat = mat.clone()
                new_mat.set(p, c)
                queue.append(new_mat)

    raise ValueError("we couldn't find a solution")


def p2(content: str) -> int:
    mat = parse_content(content)
    mat = optimize(mat)

    mat = do_it(mat)
    mat.pp()

    return compute_cost(mat)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 9: Peaceful Parlor")
assert time_it(p1, "data/09_sample01.txt") == 290521
assert time_it(p1, "data/09_sample02.txt") == 50104
assert time_it(p1, "data/09_sample03.txt") == 1853455
assert time_it(p1, "data/09_input.txt") == 7917584989

assert time_it(p2, "data/09_sample01.txt") == 662985
assert time_it(p2, "data/09_sample03.txt") == 2663193
assert time_it(p2, "data/09_input.txt") == 8683480323
