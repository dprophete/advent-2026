#!/usr/bin/env python

from dataclasses import dataclass

from utils import pp, pp_day, time_it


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

    def revrun(self, acc: int) -> int:
        if self.isPlus:
            # new = old + nb -> old = new - nb
            return acc - self.nb
        else:
            # new = nb - old -> old = nb - new
            return self.nb - acc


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


def p2(content: str) -> int:
    prg = parse_content(content)
    prg.reverse()
    accs: set[int] = {2026}
    new_accs: set[int] = set()
    for i, inst in enumerate(prg):
        if inst.cond:
            new_accs = set()
            for acc in accs:
                # reverse the cond
                if not inst.cond.run(acc):
                    new_accs.add(acc)

                maybe_acc = inst.revrun(acc)
                if inst.cond.run(maybe_acc):
                    new_accs.add(maybe_acc)
        else:
            new_accs = {inst.revrun(acc) for acc in accs}
        accs = new_accs
        pp(f"[DDA] inst {i} -> day11::new_accs {len(new_accs)}")

    print(f"[DDA] day11::accs {len(accs)}")

    return len(accs)


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 11: Sprawling Warehouse")
assert time_it(p1, "p1", "data/11_sample.txt") == 3545
assert time_it(p1, "p1", "data/11_input.txt") == 35083925
assert time_it(p2, "p2", "data/11_sample.txt") == 40
assert time_it(p2, "p2", "data/11_input.txt") == 35083925
