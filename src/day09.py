#!/usr/bin/env python

from utils import pp_day, time_it

border = "@"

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

type Point = tuple[int, int]
type Dir = tuple[int, int]

type Matrix = list[list[str]]

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


intial_dir_map: dict[str, Dir] = {
    "F": RIGHT,
    "7": LEFT,
    "L": RIGHT,
    "J": LEFT,
    "|": DOWN,
    "-": RIGHT,
}

other_dir_map: dict[str, Dir] = {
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

mat_size = 0

# --------------------------------------------------------------------------------
# generic matrix/point/dir functions
# --------------------------------------------------------------------------------


def pp(mat: Matrix):
    print()
    for line in mat:
        print("".join([char_map[c] for c in line]))
    print()


def clone(mat: Matrix) -> Matrix:
    return [row[:] for row in mat]


def at(mat: Matrix, pos: Point) -> str:
    (x, y) = pos
    if 0 <= x < mat_size and 0 <= y < mat_size:
        return mat[y][x]
    return border


def set_at(mat: Matrix, pos: Point, c: str):
    (x, y) = pos
    if 0 <= x < mat_size and 0 <= y < mat_size:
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


def add(p1: Point, p2: Point) -> Point:
    return (p1[0] + p2[0], p1[1] + p2[1])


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
    mat = [list(line) for line in content.splitlines()]
    global mat_size
    mat_size = len(mat)
    return mat


def guess_cell(mat: Matrix, pos: Point) -> str:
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
    changed = True
    while changed:
        changed = False
        for y in range(mat_size):
            for x in range(mat_size):
                p = (x, y)
                c = guess_cell(mat, p)
                if c != at(mat, p):
                    changed = True
                    set_at(mat, p, c)

    return mat


def compute_cost(mat: Matrix) -> int:
    cost = 0
    for y in range(mat_size):
        for x in range(mat_size):
            p = (x, y)
            c = at(mat, p)
            pos_factor = 1 + y + x * 1000
            cost += cost_map[c] * pos_factor
            # if c == "|":
            #     cost += 2 * pos_factor
            # elif c == "-":
            #     cost += 3 * pos_factor
            # elif c == "F":
            #     cost += 5 * pos_factor
            # elif c == "7":
            #     cost += 7 * pos_factor
            # elif c == "L":
            #     cost += 11 * pos_factor
            # elif c == "J":
            #     cost += 13 * pos_factor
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


def is_valid(mat: Matrix, max_loop_length: int) -> bool:
    try:
        # we follow a path until we reach a cell we already visited, or we reach an impasse
        pos: Point = (0, 0)  # char = F (for now)
        dir: Dir = RIGHT
        visited: set[Point] = set()
        while pos not in visited:
            visited.add(pos)
            pos = add(pos, dir)
            c = at(mat, pos)
            dir = next_dir(dir, c)

        # we reached the end of the path, let's see if we visited all the cells
        return max_loop_length == len(visited)

    except ValueError:
        # we reached an impasse
        return False


def find_loop_length(mat: Matrix) -> int:
    # pp(mat)

    # this is tricky because the loop could technically start anywhere, so we need to find a starting point
    visited: set[Point] = set()

    for y in range(mat_size):
        for x in range(mat_size):
            # we are string to find a starting point
            start: Point = (x, y)
            if start in visited:
                continue
            c_start = at(mat, start)
            if c_start == "." or c_start == "#":
                continue
            visited.add(start)

            # we have a start and dir, let's walk the path until we reach a cell we already visited, or we reach an impasse
            # print(f"[DDA] day09:: --- starting at {pos} with dir {dir} ---")
            # do_dbg = pos == (15, 1)
            pos = start
            dir: Dir = intial_dir_map[c_start]
            path_lenght = 0
            # visited2: set[Point] = set()
            while True:
                # if do_dbg:
                # print(
                # f"[DDA] day09:: len {path_lenght}: pos {pos} dir {dir} c {char_map[c]}"
                # )
                path_lenght += 1
                pos = add(pos, dir)
                if pos in visited:
                    # print(f"[DDA] day09:: loop found with length {path_lenght}")
                    return path_lenght
                visited.add(pos)
                c = at(mat, pos)
                try:
                    dir = next_dir(dir, c)
                except ValueError:
                    # we reached an impasse, we can stop this path
                    break

            # let's try to go the other way
            pos = start
            dir: Dir = other_dir_map[c_start]
            path_lenght = 0
            # visited2: set[Point] = set()
            while True:
                # if do_dbg:
                # print(
                # f"[DDA] day09:: len {path_lenght}: pos {pos} dir {dir} c {char_map[c]}"
                # )
                path_lenght += 1
                pos = add(pos, dir)
                if pos in visited:
                    # print(f"[DDA] day09:: loop found with length {path_lenght}")
                    return path_lenght
                visited.add(pos)
                c = at(mat, pos)
                try:
                    dir = next_dir(dir, c)
                except ValueError:
                    # we reached an impasse, we can stop this path
                    break

    return 0


def find_max_loop_length(mat: Matrix) -> int:
    # we just need to find all the cells that are not # or . and count them, this is the maximum length of the loop
    count = 0
    for y in range(mat_size):
        for x in range(mat_size):
            p = (x, y)
            c = at(mat, p)
            if c != "#":
                count += 1
    return count


def do_it(mat: Matrix) -> Matrix:
    max_loop_length: int = find_max_loop_length(mat)
    # print(f"[DDA] day09::max_loop_length {max_loop_length}")

    queue = [mat]
    visited: set[str] = set()
    i = 0
    while len(queue) > 0:
        i += 1
        # print(f"[DDA] day09::len(queue) {len(queue)}")
        mat = queue.pop()
        mat_sig = "".join(["".join(row) for row in mat])
        if mat_sig in visited:
            continue
        visited.add(mat_sig)
        mat = optimize(mat)

        loop_length = find_loop_length(mat)
        # print(f"[DDA] {i} -> loop_length {loop_length}")
        if loop_length == max_loop_length:
            # print(f"[DDA] solution is valid {i}")
            return mat
        if loop_length > 0:
            continue

        def add_candidates(mat: Matrix) -> bool:
            for y in range(mat_size):
                for x in range(mat_size):
                    p = (x, y)
                    c = at(mat, p)
                    if c != ".":
                        continue
                    candidates = get_candidates(mat, p)
                    if not candidates:
                        # we found a '.' with no candidates, we are in a dead end
                        return True

                    for c in candidates:
                        new_mat = clone(mat)
                        set_at(new_mat, p, c)
                        queue.append(new_mat)

                    return True
            return False

        should_continue = add_candidates(mat)

        if should_continue:
            continue

        # if no candidates were added we basically have a potencial solution
        # pp(mat)
        # can we detect looping? if we have a solution, we can return it
        # if is_valid(mat, max_loop_length):
        # if find_loop_length(mat) == max_loop_length:
        #     print(f"[DDA] day09:: solution is valid {i}")
        #     return mat
        # else:
        # print(f"[DDA] day09:: solution is invalid {i}")

    raise ValueError(f"[DDA] day09:: we couldn't find a solution after {i} tries")


def p2(content: str) -> int:
    mat = parse_content(content)
    mat = optimize(mat)

    mat = do_it(mat)
    pp(mat)

    return compute_cost(mat)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 9: Peaceful Parlor")
assert time_it(p1, "p1", "data/09_sample01.txt") == 290521
assert time_it(p1, "p1", "data/09_sample02.txt") == 50104
assert time_it(p1, "p1", "data/09_sample03.txt") == 1853455
assert time_it(p1, "p1", "data/09_input.txt") == 7917584989

assert time_it(p2, "p2", "data/09_sample01.txt") == 662985
assert time_it(p2, "p2", "data/09_sample03.txt") == 2663193
assert time_it(p2, "p2", "data/09_input.txt") == 8683480323
