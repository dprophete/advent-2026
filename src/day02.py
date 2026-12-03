#!/usr/bin/env python

from utils import pp_day, time_it

tape = "roygbv"
tape2 = tape + tape


def get_distance(content: str) -> int:
    pos = 0
    dist = 0
    for c in content:
        # find next occurrence of c in tape2 starting from pos
        new_pos = tape2.find(c, pos + 1)
        dist += new_pos - pos
        pos = new_pos % len(tape)
    return dist


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def p1(content: str) -> int:
    return get_distance(content)


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


score = {"r": 0, "v": 1, "b": 2, "g": 3, "y": 4, "o": 5}


def p2(content: str) -> int:
    sorted_content = "".join(sorted(content, key=lambda x: score[x]))
    return get_distance(sorted_content)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 2: Fulminating Farmland")
assert time_it(p1, "p1", "data/02_sample01.txt") == 16
assert time_it(p1, "p1", "data/02_sample02.txt") == 11
assert time_it(p1, "p1", "data/02_sample03.txt") == 30
assert time_it(p1, "p1", "data/02_sample04.txt") == 35
assert time_it(p1, "p1", "data/02_input.txt") == 3665
assert time_it(p2, "p2", "data/02_sample05.txt") == 32
assert time_it(p2, "p2", "data/02_sample06.txt") == 33
assert time_it(p2, "p2", "data/02_sample07.txt") == 55
assert time_it(p2, "p2", "data/02_sample08.txt") == 103
assert time_it(p2, "p2", "data/02_input.txt") == 6031
