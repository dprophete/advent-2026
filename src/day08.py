#!/usr/bin/env python


from utils import pp_day, time_it

type Range = tuple[int, int]

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def compute_until(max_len: int, seed: str) -> str:
    i = 0
    while len(seed) <= max_len:
        part = seed[i : i + i + 1]
        seed = seed + part[::-1]
        i += 1
    return seed


def parse_content(content: str) -> tuple[str, int, int]:
    (seed_line, start_line, len_line) = content.splitlines()
    seed = seed_line.split(": ")[1]
    start = int(start_line.split(": ")[1])
    length = int(len_line.split(": ")[1])
    return seed, start, length


def p1(content: str) -> str:
    seed, start, length = parse_content(content)
    seed = compute_until(start + length, seed)
    return seed[start - 1 : start - 1 + length]


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def p2(content: str) -> str:
    seed, start, length = parse_content(content)
    start += 100000000000000

    final_start = start - 1
    final_end = start - 1 + length

    # return block which was the orignal of a given block
    def find_src_range(final: Range) -> Range | None:
        (check_start, check_end) = final
        i = 0
        len_seed = len(seed)
        while len_seed <= check_end:
            len_block = i + 1
            src_start = i
            src_end = src_start + len_block
            dst_start = len_seed
            dst_end = dst_start + len_block

            if dst_start <= check_start and dst_end >= check_end:
                # we will reverse the block, so we need to compute the src range accordingly
                check_len = check_end - check_start
                rev_src_start = src_start + dst_end - check_end
                return (rev_src_start, rev_src_start + check_len)

            len_seed = dst_end
            i += 1

        return None

    range = (final_start, final_end)
    stack: list[Range] = []
    while True:
        range = find_src_range(range)
        if range == None:
            break
        stack.append(range)

    first = stack.pop()
    seed1 = compute_until(first[1], seed)

    val = seed1[first[0] : first[1]]

    if len(stack) % 2 == 0:
        val = val[::-1]

    return val


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 8: Word Pass")
assert time_it(p1, "p1", "data/08_sample.txt") == "dceacbed"
assert time_it(p1, "p1", "data/08_input.txt") == "cjnrskcjnpwnrwcj"
assert time_it(p2, "p2", "data/08_sample.txt") == "edebcaac"
assert time_it(p2, "p2", "data/08_input.txt") == "npwsknjnpwskcjrn"
