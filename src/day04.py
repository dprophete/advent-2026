#!/usr/bin/env python

import itertools
import math
from collections.abc import Iterator

from utils import pp_day, time_it


def parse_content(content: str) -> list[str]:
    return [line for line in content.splitlines()]


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def nb_instructions(code: str) -> int:
    # see if we only have the same char
    if len(set(code)) == 1:
        return 1
    # see if we have NO '?' in the code
    if "?" not in code:
        return inner_nb_instructions(code, len(code))
    # see if we have all the same characters in the code except for some ?s
    if len(set(code) - {"?"}) == 1:
        return 1
    # let's find the smallest inner_solve_code for all candidates
    min_len = len(code)
    count = 0
    for candidate in candidates(code):
        count += 1
        if count % 10000 == 0:
            print(f"count: {count}, min_len: {min_len}")
        if len(set(candidate)) >= min_len:
            continue
        mb_min_len = inner_nb_instructions(candidate, min_len)
        # if (code == "o??v???y" and mb_min_len == 5) or (
        #     code == "??bg?v??" and mb_min_len == 4
        # ):
        #     print(f"[DDA] day04:: candidate: {candidate}, mb_min_len: {mb_min_len}")
        #
        min_len = min(min_len, mb_min_len)
    # print(f"[DDA] day04:: nb_instructions: code: {code}, min_len: {min_len}")
    return min_len


def candidates(code: str) -> Iterator[str]:
    colors = set(code)
    # every way to fill the '?'s with colors, e.g. "r?" -> "rr", "ro", ..., "rv"
    parts = [colors if c == "?" else c for c in code]
    for combo in itertools.product(*parts):
        yield "".join(combo)


def inner_nb_instructions(code: str, current_min: int) -> int:
    len_code = len(code)
    min_len = len(set(code))
    for i in range(min_len, current_min):
        pattern = code[:i]
        len_pattern = i
        test_pattern = pattern * (math.ceil(len_code / len_pattern))
        if test_pattern[:len_code] == code:
            return len_pattern
    return len_code


def p1(content: str) -> int:
    codes = parse_content(content)
    all_instructions = [nb_instructions(code) for code in codes]
    return sum(all_instructions)


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def p2(content: str) -> int:
    codes = parse_content(content)
    code = "".join(codes)
    return nb_instructions(code)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 4: Perilous Pier")
assert time_it(p1, "p1", "data/04_sample1.txt") == 16
assert time_it(p1, "p1", "data/04_input.txt") == 7954
# assert time_it(p2, "p2", "data/04_sample2.txt") == 16
# assert time_it(p2, "p2", "data/04_sample.txt") == 193_050
# assert time_it(p2, "p2", "data/04_input.txt") == 294_123_312
