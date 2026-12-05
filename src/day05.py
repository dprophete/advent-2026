#!/usr/bin/env python

import itertools
from collections.abc import Callable
from dataclasses import dataclass

from typing_extensions import override

from utils import pp_day, time_it  # noqa: I001

Op = Callable[[int], int]


@dataclass
class Button:
    btn: str
    op: Op

    @override
    def __repr__(self) -> str:
        return self.btn


def op_set(val: int) -> Op:
    return lambda current: val if current == 0 else current * 10 + val


def op_mult(val: int) -> Op:
    return lambda current: val * current


def op_div(val: int) -> Op:
    return lambda current: current // val


def op_repl(v1: int, v2: int) -> Op:
    return lambda current: int(str(current).replace(str(v1), str(v2)))


def op_oct() -> Op:
    return lambda current: int(oct(current)[2:])


def op_bksp() -> Op:
    return lambda current: current // 10


def parse_btn(btn: str) -> Button:
    return Button(btn, parse_op(btn))


def parse_op(btn: str) -> Op:
    btn = btn[1:-1]
    if btn == "oct":
        return op_oct()
    if btn == "bksp":
        return op_bksp()
    if btn[0] == "*":
        return op_mult(int(btn[1:]))
    if btn[0] == "/":
        return op_div(int(btn[1:]))
    if btn[1:3] == "->":
        return op_repl(int(btn[0]), int(btn[3]))
    return op_set(int(btn))


def parse_content(content: str) -> list[Button]:
    return [parse_btn(btn) for btn in content.split(" ")]


def apply_btns(btns: list[Button]) -> int:
    current = 0
    for btn in btns:
        current = btn.op(current)
    return current


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def p1(content: str) -> int:
    btns = parse_content(content)
    vals: set[int] = set()
    for b in btns:
        vals.add(apply_btns([b]))
    for b1, b2 in itertools.product(btns, repeat=2):
        vals.add(apply_btns([b1, b2]))
    for b1, b2, b3 in itertools.product(btns, repeat=3):
        vals.add(apply_btns([b1, b2, b3]))

    return sum(vals)


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# def p2(content: str) -> int:
#     codes = parse_content(content)
#     code = "".join(codes)
#     return find_min_length(code)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 5: Rhythmic Factory")
assert time_it(p1, "p1", "data/05_sample.txt") == 4268
assert time_it(p1, "p1", "data/05_input.txt") == 18798
# assert time_it(p2, "p2", "data/05_sample.txt") == 16
# assert time_it(p2, "p2", "data/05_input.txt") == 1755
