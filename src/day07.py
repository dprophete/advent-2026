#!/usr/bin/env python

from dataclasses import dataclass

from z3 import ArithRef, ModelRef, RatNumRef, Real, Solver, sat

from matrix import *
from utils import pp_day, time_it


@dataclass
class NodeAt:
    var: str
    at: Point


@dataclass
class NodeFrom:
    var: str
    tx: Point
    src: str


@dataclass
class NodeBetween:
    var: str
    nd1: str
    nd2: str


type Node = NodeAt | NodeFrom | NodeBetween

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def parse_node(line: str) -> Node:
    words = line.split(" ")

    # E is at 10379,13888
    if words[2] == "at":
        x, y = words[3].split(",")
        x = int(x)
        y = int(y)
        var = words[0]
        return NodeAt(var, (x, y))

    # B is +17,-161 from A
    elif words[3] == "from":
        dx, dy = words[2].split(",")
        dx = int(dx)
        dy = int(dy)
        var = words[0]
        src = words[4]
        return NodeFrom(var, (dx, dy), src)

    # D is between E and B
    elif words[2] == "between":
        # var1 --- var --- var2
        var = words[0]
        var1 = words[3]
        var2 = words[5]
        return NodeBetween(var, var1, var2)

    else:
        raise ValueError(f"Unknown line: {line}")


def parse_content(content: str) -> list[Node]:
    return [parse_node(line) for line in content.splitlines()]


def resolve_node(nodes: dict[str, Node], node_name: str) -> Point:
    resolved: dict[str, Point] = {}

    def inner(node_name: str) -> Point:
        node: Node = nodes[node_name]

        res = resolved.get(node.var)
        if res is not None:
            # already resolved
            return res

        res = (0, 0)  # default value for unresolved nodes

        if isinstance(node, NodeAt):
            res = node.at

        if isinstance(node, NodeFrom):
            res = add(inner(node.src), node.tx)

        if isinstance(node, NodeBetween):
            # we can resolve var
            (x1, y1) = inner(node.nd1)
            (x2, y2) = inner(node.nd2)
            res = ((x1 + x2) // 2, (y1 + y2) // 2)

        resolved[node.var] = res
        return res

    return inner(node_name)


def p1(content: str) -> Point:
    node_list = parse_content(content)
    nodes = {node.var: node for node in node_list}

    return resolve_node(nodes, "SHOVEL")


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def p2(solve_for: str):
    def inner(content: str) -> Point:
        node_list = parse_content(content)
        nodes = {node.var: node for node in node_list}

        return resolve_node(nodes, solve_for)

    inner.__name__ = f"p2 - {solve_for}"
    return inner


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 7: Lava Flows")
assert time_it(p1, "data/07_sample.txt") == (10185, 13797)
assert time_it(p1, "data/07_input.txt") == (18360, 14915)
assert time_it(p2("SHOVEL"), "data/07_sample.txt") == (10185, 13797)
assert time_it(p2("SHOVEL"), "data/07_input.txt") == (18360, 14915)
# assert time_it(p2("X"), "data/07_input.txt") == (16807, 12500)
