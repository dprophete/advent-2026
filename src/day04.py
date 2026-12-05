#!/usr/bin/env python


from utils import pp_day, time_it


def parse_content(content: str) -> list[str]:
    return [line for line in content.splitlines()]


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


# check if two strings are "maybe equal", meaning that they are equal except for '?'s which can match any character
def is_mb_equal(str1: str, str2: str) -> bool:
    return all(c1 == c2 or c1 == "?" or c2 == "?" for c1, c2 in zip(str1, str2))


# pad the string with '?'s to make it a multiple of len_chunk
def pad_str(s: str, len_chunk: int) -> str:
    len_s = len(s)
    if len_s % len_chunk == 0:
        return s
    return s + "?" * (len_chunk - (len_s % len_chunk))


# split the string into chunks of length len_chunk
def all_chunks(s: str, len_chunk: int) -> list[str]:
    return [s[i : i + len_chunk] for i in range(0, len(s), len_chunk)]


def are_all_chunks_mb_equals(chunks: list[str]) -> bool:
    len_chunks = len(chunks)
    for i in range(len_chunks):
        for j in range(i + 1, len_chunks):
            if not is_mb_equal(chunks[i], chunks[j]):
                return False
    return True


def find_min_length(code: str) -> int:
    excluded: set[int] = set()

    len_code = len(code)
    for i in range(1, len_code):
        code_ext = pad_str(code, i)
        chunks = all_chunks(code_ext, i)

        if not are_all_chunks_mb_equals(chunks):
            excluded.add(i)

    potential = set(range(1, len_code + 1)) - excluded
    return min(potential)


def p1(content: str) -> int:
    codes = parse_content(content)
    all_lengths = [find_min_length(code) for code in codes]
    return sum(all_lengths)


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def p2(content: str) -> int:
    codes = parse_content(content)
    code = "".join(codes)
    return find_min_length(code)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 4: Perilous Pier")
assert time_it(p1, "p1", "data/04_sample1.txt") == 16
assert time_it(p1, "p1", "data/04_input.txt") == 7954
assert time_it(p2, "p2", "data/04_sample2.txt") == 16
assert time_it(p2, "p2", "data/04_input.txt") == 1755
