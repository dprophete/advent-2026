#!/usr/bin/env python


from utils import pp_day, time_it

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def parse_content(content: str) -> tuple[str, int, int]:
    (seed_line, start_line, len_line) = content.splitlines()
    seed = seed_line.split(": ")[1]
    start = int(start_line.split(": ")[1])
    length = int(len_line.split(": ")[1])
    return seed, start, length


def p1(content: str) -> str:
    seed, start, length = parse_content(content)

    i = 0
    while len(seed) < start + length:
        part = seed[i : i + i + 1]
        seed = seed + part[::-1]
        i += 1

    return seed[start - 1 : start - 1 + length]


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 8: Word Pass")
assert time_it(p1, "p1", "data/08_sample.txt") == "dceacbed"
assert time_it(p1, "p1", "data/08_input.txt") == "cjnrskcjnpwnrwcj"
# assert time_it(p2, "p2", "data/08_sample.txt") == 16
# assert time_it(p2, "p2", "data/08_input.txt") == 1755
