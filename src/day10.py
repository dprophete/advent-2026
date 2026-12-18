#!/usr/bin/env python

from math import prod

from matrix import *
from utils import pp_day, time_it
from collections import deque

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


def parse_content(content: str) -> list[Matrix]:
    regions = content.split("\n\n")

    def create_mx(region: str) -> Matrix:
        mat = [list(line) for line in region.splitlines()]
        w = len(mat[0])
        h = len(mat)
        return Matrix(w, h, mat, char_map)

    return [create_mx(region) for region in regions]


def find_path(region: Matrix, start: Point) -> int:
    print(f"[DDA] day10::find_path2(region, start) {find_path2(region, start)}")
    return len(find_path2(region, start))
    # BFS to find the shortest path from start to any of the targets
    # queue: list[tuple[Point, int]] = [(start, 1)]  # pos, path
    # visited: set[Point] = set()
    # while queue:
    #     (current, dist) = queue.pop()
    #     if current in visited:
    #         continue
    #     visited.add(current)
    #     for neighbor in neighboors(current):
    #         c = region.at(neighbor)
    #         if c == "S":
    #             return dist
    #         if c == ".":
    #             queue.append((neighbor, dist + 1))
    # print(f"[DDA] day10:: cant find path from {start}")
    # return -1


def solve_region(region: Matrix) -> int:
    region.pp()
    robots = region.find_all("@")
    count = 0
    for r in robots:
        count += find_path(region, r)
    return count


def p1(content: str) -> int:
    regions = parse_content(content)
    return prod([solve_region(region) for region in regions])


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def find_path2(region: Matrix, start: Point) -> list[Point]:
    # BFS to find the shortest path from start to any of the targets
    queue: deque[tuple[Point, list[Point]]] = deque([(start, [])])  # pos, path
    visited: set[Point] = set()
    while queue:
        (current, path) = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        for neighbor in neighboors(current):
            c = region.at(neighbor)
            if c == "S":
                return path + [neighbor]
            if c == ".":
                queue.append((neighbor, path + [neighbor]))
    return []


def find_multi_path(region: Matrix, starts: list[Point]) -> int:
    # all BFS
    all_bfs: dict[int, set[Point]] = {
        idx: set(find_path2(region, start) + [start])
        for (idx, start) in enumerate(starts)
    }
    # for idx, bfs in all_bfs.items():
    #     r = region.clone()
    #     for p in bfs:
    #         r.set(p, "X")
    #     r.pp()
    #     print(f"[DDA] day10:: all_bfs[{idx}] = {bfs}")

    # BFS to find the shortest path from start to any of the targets
    queue: deque[tuple[list[tuple[int, Point]], str, int]] = deque(
        [([(idx, start) for (idx, start) in enumerate(starts)], "", 0)]
    )  # [(idx, positions)], path, distance
    visited: set[tuple[Point, ...]] = set()  # we can't use a list in a set

    for start in starts:
        region.set(start, ".")  # we don't want to block the robots at the start

    count = 0
    while queue:
        count += 1
        (pts, dirs, dist) = queue.popleft()
        if count % 100000 == 0:
            print(f"[DDA] day10:: BFS count={count} queue={len(queue)} dist={dist}")
            r = region.clone()
            for _, pt in pts:
                r.set(pt, "@")
            r.pp()
        # pts2 = tuple(pts)
        # if pts2 in visited:
        #     continue
        # visited.add(pts2)

        for dir in [UP, RIGHT, DOWN, LEFT]:
            next_pts: list[tuple[int, Point]] = []
            moved_one = False
            for idx, pt in pts:
                next_pt = add(pt, dir)
                c = region.at(next_pt)
                if c == ".":
                    # we can move
                    moved_one = True
                    next_pts.append((idx, next_pt))
                elif c == "S":
                    # we can move and we have arrived
                    moved_one = True
                else:
                    # we are not moving
                    next_pts.append((idx, pt))

            if moved_one:
                if next_pts == []:
                    # everybody has arrived -> we are done
                    print(
                        f"[DDA] day10:: found path from {starts} -> {dirs + pp_dir_map[dir]} ({dist + 1})"
                    )
                    return dist + 1

                next_pts2 = tuple(pt for (_, pt) in next_pts)
                if next_pts2 not in visited:
                    visited.add(next_pts2)

                    # if we all came back to where we started, don't continue
                    if all(pt == starts[idx] for idx, pt in next_pts):
                        print(
                            f"[DDA] day10:: ################ we came back to where we started -> dropping"
                        )
                        continue

                    # let's see if at least one of the robots is on a proper path
                    for idx, pt in next_pts:
                        ideal_path = all_bfs[idx]
                        if pt in ideal_path:
                            queue.append((next_pts, dirs + pp_dir_map[dir], dist + 1))
                            break
                    # break
                    # else:
                    # print(f"[DDA] day10:: dropping")

    print(f"[DDA] day10:: cant find path from {starts}")
    return -1


def solve_region2(region: Matrix) -> int:
    region.pp()
    robots = region.find_all("@")
    return find_multi_path(region, robots)


def p2(content: str) -> int:
    regions = parse_content(content)
    return prod([solve_region2(region) for region in regions])


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 10: Icy Expanse")
# assert time_it(p1, "p1", "data/10_sample.txt") == 48384
# assert time_it(p1, "p1", "data/10_input.txt") == 38849740800
assert time_it(p2, "p2", "data/10_sample.txt") == 21 * 16 * 34
assert time_it(p2, "p2", "data/10_input.txt") == 38849740800
