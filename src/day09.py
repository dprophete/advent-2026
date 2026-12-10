#!/usr/bin/env python

from utils import pp_day, run_it, time_it

border = "@"

char_map = {
    ".": "·",
    "|": "│",
    "-": "─",
    "F": "╭",
    "7": "╮",
    "L": "╰",
    "J": "╯",
    "#": "#",
}

type Point = tuple[int, int]

type Matrix = list[str]


def add_border(mat: Matrix) -> Matrix:
    size = len(mat)
    new_mat = [border * (size + 2)]
    for line in mat:
        new_mat.append(border + line + border)
    new_mat.append(border * (size + 2))
    return new_mat


def pp(mat: Matrix):
    print()
    for line in mat:
        for c in line:
            print(char_map[c], end="")
        print()
        # print(line)
    print()


def at(mat: Matrix, pos: Point) -> str:
    (x, y) = pos
    size = len(mat)
    if 0 <= x < size and 0 <= y < size:
        return mat[y][x]
    return border


def set(mat: Matrix, pos: Point, c: str):
    (x, y) = pos
    size = len(mat)
    if 0 <= x < size and 0 <= y < size:
        mat[y] = mat[y][:x] + c + mat[y][x + 1 :]


def around(pos: Point) -> list[Point]:
    (x, y) = pos

    # 123
    # 4 6
    # 678
    return [
        (x - 1, y - 1),
        (x + 0, y - 1),
        (x + 1, y - 1),
        (x - 1, y + 0),
        (x + 1, y + 0),
        (x - 1, y + 1),
        (x + 0, y + 1),
        (x + 1, y + 1),
    ]


def get_around(mat: Matrix, pos: Point) -> list[str]:
    return [at(mat, p) for p in around(pos)]


def neighboors(pos: Point) -> list[Point]:
    (x, y) = pos

    #  1
    # 2 3
    #  4
    return [
        (x + 0, y - 1),
        (x - 1, y + 0),
        (x + 1, y + 0),
        (x + 0, y + 1),
    ]


def get_neighboors(mat: Matrix, pos: Point) -> list[str]:
    return [at(mat, p) for p in neighboors(pos)]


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


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def parse_content(content: str) -> list[str]:
    return [line for line in content.splitlines()]


def inspect_cell(mat: Matrix, pos: Point) -> str:
    cell = at(mat, pos)
    if cell != ".":
        return cell

    # see if we can connect 2 corner shapes
    (up, left, right, down) = get_neighboors(mat, pos)

    cr = connect_right(right)
    ccr = could_connect_right(right)
    cl = connect_left(left)
    ccl = could_connect_left(left)
    cu = connect_up(up)
    ccu = could_connect_up(up)
    cd = connect_down(down)
    ccd = could_connect_down(down)

    if cr and cl and not cu and not cd:
        return "-"
    if cd and cu and not cr and not cl:
        return "|"

    # if we have more than 2 dots, we don't know what to do
    if len([c for c in [up, left, right, down] if c == "."]) > 2:
        return cell

    # TODO: should also take borders into account
    # if left in "|" and right == "|" and ccu and ccd:
    #     return "|"
    # if up == "-" and down == "-" and ccl and ccr:
    # return "-"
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


def compute_mat(content: str) -> Matrix:
    mat = parse_content(content)
    size = len(mat)

    old_mat = mat[:]
    while True:
        for y in range(size):
            for x in range(size):
                p = (x, y)
                set(mat, p, inspect_cell(mat, p))

        if mat == old_mat:
            break
        # pp(mat)
        old_mat = mat[:]

    # print(
    #     "--------------------------------------------------------------------------------"
    # )
    return mat


def p1(content: str) -> int:
    mat = compute_mat(content)
    pp(mat)
    size = len(mat)
    cost = 0
    for y in range(size):
        for x in range(size):
            p = (x, y)
            c = at(mat, p)
            pos_factor = 1 + y + x * 1000
            if c == "|":
                cost += 2 * pos_factor
            elif c == "-":
                cost += 3 * pos_factor
            elif c == "F":
                cost += 5 * pos_factor
            elif c == "7":
                cost += 7 * pos_factor
            elif c == "L":
                cost += 11 * pos_factor
            elif c == "J":
                cost += 13 * pos_factor
    return cost


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 9: Peaceful Parlor")
# assert run_it(compute_mat, "data/09_sample01.txt") == run_it(
#     parse_content, "data/09_resp01.txt"
# )
# assert run_it(compute_mat, "data/09_sample03.txt") == run_it(
#     parse_content, "data/09_resp03.txt"
# )
assert time_it(p1, "p1", "data/09_resp01.txt") == 290521
assert time_it(p1, "p1", "data/09_sample02.txt") == 50104
assert time_it(p1, "p1", "data/09_sample03.txt") == 1853455
assert time_it(p1, "p1", "data/09_input.txt") == 7917584989
# assert time_it(p2, "p2", "data/09_input.txt") == 1622
