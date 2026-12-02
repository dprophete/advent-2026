#!/usr/bin/env python

import math

from utils import pp_day, time_it


def parse_content(content: str) -> list[int]:
    return [int(line) for line in content.splitlines()]


def count(nbs: list[int]) -> dict[int, int]:
    counts: dict[int, int] = {}
    for nb in nbs:
        counts[nb] = counts.get(nb, 0) + 1
    return counts


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def p1(content: str) -> int:
    counts = count(parse_content(content))
    top_pairs = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:3]
    top3s = [nb for nb, _ in top_pairs]
    return math.prod(top3s)


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def p2(content: str) -> int:
    counts = count(parse_content(content))
    top_pairs = sorted(counts.items(), key=lambda x: x[1])[:3]
    top3s = [nb for nb, _ in top_pairs]
    return math.prod(top3s)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 1: Dusty Shed")
assert time_it(p1, "p1", "data/01_sample.txt") == 186_276
assert time_it(p1, "p1", "data/01_input.txt") == 64_195_560
assert time_it(p2, "p2", "data/01_sample.txt") == 193_050
assert time_it(p2, "p2", "data/01_input.txt") == 294_123_312
