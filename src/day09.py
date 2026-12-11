#!/usr/bin/env python

from utils import pp_day, time_it

border = "@"

char_map = {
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

type Point = tuple[int, int]
type Dir = tuple[int, int]

type Matrix = list[list[str]]

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


def add(p1: Point, p2: Point) -> Point:
    return (p1[0] + p2[0], p1[1] + p2[1])


def pp(mat: Matrix):
    print()
    for line in mat:
        print("".join([char_map[c] for c in line]))
    print()


def clone(mat: Matrix) -> Matrix:
    return [row[:] for row in mat]


def at(mat: Matrix, pos: Point) -> str:
    (x, y) = pos
    size = len(mat)
    if 0 <= x < size and 0 <= y < size:
        return mat[y][x]
    return border


def set_at(mat: Matrix, pos: Point, c: str):
    (x, y) = pos
    size = len(mat)
    if 0 <= x < size and 0 <= y < size:
        mat[y][x] = c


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


def parse_content(content: str) -> Matrix:
    return [list(line) for line in content.splitlines()]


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


def optimize(mat: Matrix) -> Matrix:
    size = len(mat)

    changed = True
    while changed:
        changed = False
        for y in range(size):
            for x in range(size):
                p = (x, y)
                c = inspect_cell(mat, p)
                if c != at(mat, p):
                    changed = True
                    set_at(mat, p, c)

    # print(
    #     "--------------------------------------------------------------------------------"
    # )
    return mat


def compute_cost(mat: Matrix) -> int:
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


def p1(content: str) -> int:
    mat = parse_content(content)
    mat = optimize(mat)
    return compute_cost(mat)


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def get_candidates(mat: Matrix, pos: Point) -> list[str]:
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


def next_dir(dir: Dir, c: str) -> Dir:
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


def has_no_loops(mat: Matrix) -> bool:
    try:
        size = len(mat)

        pos: Point = (0, 0)  # char = F (for now)
        dir: Dir = RIGHT
        visited: set[Point] = set()
        while pos not in visited:
            visited.add(pos)
            pos = add(pos, dir)
            c = at(mat, pos)
            dir = next_dir(dir, c)

        nb_visited = len(visited)

        # let's see how many cells are not empty
        nb_cells = 0
        for y in range(size):
            for x in range(size):
                p = (x, y)
                c = at(mat, p)
                if c != "." and c != "#":
                    nb_cells += 1

        return nb_visited == nb_cells
    except ValueError:
        return False


def do_it(mat: Matrix) -> Matrix:
    queue = [mat]
    size = len(mat)
    i = 0
    while len(queue) > 0:
        mat = queue.pop()
        mat = optimize(mat)

        # return true if we had to make some changes
        def check_candidates(mat: Matrix) -> bool:
            for y in range(size):
                for x in range(size):
                    p = (x, y)
                    c = at(mat, p)
                    if c != ".":
                        continue
                    candidates = get_candidates(mat, p)
                    if not candidates:
                        continue

                    for c in candidates:
                        new_mat = clone(mat)
                        set_at(new_mat, p, c)
                        queue.append(new_mat)

                    return True
            return False

        res = check_candidates(mat)
        if not res:
            i += 1
            # print(f"[DDA] day09:: checking solution for mat")
            # pp(mat)
            # can we detect looping? if we have a solution, we can return it
            if has_no_loops(mat):
                print(f"[DDA] day09:: solution is valid {i}")
                break
            else:
                print(f"[DDA] day09:: solution is invalid {i}")

    return mat


def p2(content: str) -> int:
    mat = parse_content(content)
    mat = optimize(mat)
    pp(mat)

    mat = do_it(mat)
    pp(mat)

    return compute_cost(mat)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 9: Peaceful Parlor")
# assert time_it(p1, "p1", "data/09_sample01.txt") == 290521
# assert time_it(p1, "p1", "data/09_sample02.txt") == 50104
# assert time_it(p1, "p1", "data/09_sample03.txt") == 1853455
# assert time_it(p1, "p1", "data/09_input.txt") == 7917584989

# assert time_it(p2, "p2", "data/09_sample01.txt") == 662985
# assert time_it(p2, "p2", "data/09_sample03.txt") == 2663193
assert time_it(p2, "p2", "data/09_input.txt") == 8923199226
