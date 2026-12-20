#!/usr/bin/env python

from dataclasses import dataclass

from utils import pp_day, time_it


@dataclass
class Interval:
    # interval is [start, end] (it contains both start and end)
    start: int
    end: int

    def size(self) -> int:
        return self.end - self.start + 1

    # [start, end] -> [-end, -start]
    def reverse(self) -> "Interval":
        return Interval(-self.end, -self.start)

    def pp(self) -> str:
        return f"[{self.start:,}..{self.end:,}]"


@dataclass
class Cond:
    nb: int
    isGreater: bool  # true -> acc > nb, false -> acc < nb

    def run(self, acc: int) -> bool:
        if self.isGreater:
            return acc > self.nb
        else:
            return acc < self.nb


@dataclass
class Inst:
    nb: int
    isPlus: bool  # true -> acc = acc + nb, false -> acc = nb - acc
    cond: Cond | None

    def run(self, acc: int) -> int:
        if self.cond and not self.cond.run(acc):
            return acc
        if self.isPlus:
            return acc + self.nb
        else:
            return self.nb - acc

    def revrun_interval(self, acc: Interval) -> Interval:
        nb = self.nb
        if self.isPlus:
            # new = old + nb -> old = new - nb
            return Interval(acc.start - nb, acc.end - nb)

        else:
            # new = nb - old -> old = nb - new
            return Interval(nb - acc.end, nb - acc.start)

    def revrun_intervals(self, accs: list[Interval]) -> list[Interval]:
        res = [self.revrun_interval(acc) for acc in accs]
        if not self.isPlus:
            res.reverse()
        return res


# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def parse_cond(words: list[str]) -> Cond | None:
    if len(words) > 5 and words[5] == "if":
        return Cond(int(words[8]), words[7] == ">")
    return None


def parse_inst(line: str) -> Inst:
    words = line.split(" ")
    cond = parse_cond(words)
    if line.startswith("acc = acc + "):
        return Inst(int(words[4]), True, cond)
    else:
        return Inst(int(words[2]), False, cond)


def parse_content(content: str) -> list[Inst]:
    return [parse_inst(line) for line in content.splitlines()]


def p1(content: str) -> int:
    prg = parse_content(content)
    acc = 2026
    for inst in prg:
        acc = inst.run(acc)
    return acc


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def keep_for_not_cond(accs: list[Interval], cond: Cond) -> list[Interval]:
    res: list[Interval] = []

    for acc in accs:
        start = acc.start
        end = acc.end
        nb = cond.nb
        if cond.isGreater:
            # the cond to test is acc <= nb
            if start > nb:
                continue
            if end <= nb:
                res.append(acc)
            else:
                res.append(Interval(start, nb))
        else:
            # the cond to test is acc >= nb
            if start >= nb:
                res.append(acc)
            elif end < nb:
                continue
            else:
                res.append(Interval(nb, end))

    return res


def keep_for_cond(accs: list[Interval], cond: Cond) -> list[Interval]:
    res: list[Interval] = []

    for acc in accs:
        start = acc.start
        end = acc.end
        nb = cond.nb
        if cond.isGreater:
            # the cond to test is acc > nb
            if start > nb:
                res.append(acc)
            elif end <= nb:
                continue
            else:
                res.append(Interval(nb + 1, end))
        else:
            # the cond to test is acc < nb
            if start >= nb:
                continue
            elif end < nb:
                res.append(acc)
            else:
                res.append(Interval(start, nb - 1))

    return res


def merge_intervals(accs: list[Interval]) -> list[Interval]:
    accs = sorted(accs, key=lambda acc: acc.start)
    res: list[Interval] = []
    for acc in accs:
        if len(res) == 0:
            res.append(acc)
        else:
            last = res[-1]
            if last.end + 1 >= acc.start:
                # we can merge them
                res[-1] = Interval(last.start, max(last.end, acc.end))
            else:
                res.append(acc)
    return res


def p2(content: str) -> int:
    prg = parse_content(content)
    prg.reverse()
    accs: list[Interval] = [Interval(2026, 2026)]
    new_accs: list[Interval] = []
    for inst in prg:
        rev_accs = inst.revrun_intervals(accs)

        if inst.cond:
            new_accs = keep_for_not_cond(accs, inst.cond)
            new_accs2 = keep_for_cond(rev_accs, inst.cond)
            new_accs = new_accs + new_accs2
        else:
            new_accs = rev_accs

        accs = merge_intervals(new_accs)

    return sum([acc.size() for acc in accs])


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 11: Sprawling Warehouse")
assert time_it(p1, "p1", "data/11_sample.txt") == 3545
assert time_it(p1, "p1", "data/11_input.txt") == 35083925
assert time_it(p2, "p2", "data/11_sample.txt") == 40
assert time_it(p2, "p2", "data/11_input.txt") == 133742684096692
