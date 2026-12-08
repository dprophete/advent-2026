#!/usr/bin/env python

from collections import defaultdict
from dataclasses import dataclass

from utils import pp_day, time_it

Point = tuple[int, int]


@dataclass
class NodeAt:
    x: int
    y: int


@dataclass
class NodeFrom:
    dx: int
    dy: int
    src: str


@dataclass
class NodeBetween:
    nd1: str
    nd2: str


type Node = NodeAt | NodeFrom | NodeBetween

Graph = dict[str, Node]
Conns = defaultdict[str, set[str]]

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def parse_content(content: str) -> tuple[Graph, Conns]:
    graph: Graph = {}
    conns: Conns = defaultdict(set)
    for line in content.splitlines():
        words = line.split(" ")

        # E is at 10379,13888
        if words[2] == "at":
            x, y = words[3].split(",")
            x = int(x)
            y = int(y)
            var = words[0]
            graph[var] = NodeAt(x, y)
            continue

        # B is +17,-161 from A
        if words[3] == "from":
            dx, dy = words[2].split(",")
            dx = int(dx)
            dy = int(dy)
            var = words[0]
            src = words[4]
            graph[var] = NodeFrom(dx, dy, src)
            conns[src].add(var)
            continue

        # D is between E and B
        if words[2] == "between":
            var = words[0]
            var1 = words[3]
            var2 = words[5]
            graph[var] = NodeBetween(var1, var2)
            conns[var1].add(var)
            conns[var2].add(var)

    return (graph, conns)


def p1(content: str) -> Point:
    (graph, _) = parse_content(content)
    resolved: dict[str, NodeAt] = {
        var: node for var, node in graph.items() if isinstance(node, NodeAt)
    }

    def resolve():
        found_one = False

        for var, node in graph.items():
            if isinstance(node, NodeFrom) and node.src in resolved:
                src_node = resolved[node.src]
                resolved[var] = NodeAt(src_node.x + node.dx, src_node.y + node.dy)
                graph[var] = resolved[var]
                found_one = True
            elif (
                isinstance(node, NodeBetween)
                and node.nd1 in resolved
                and node.nd2 in resolved
            ):
                nd1_node = resolved[node.nd1]
                nd2_node = resolved[node.nd2]
                x = (nd1_node.x + nd2_node.x) // 2
                y = (nd1_node.y + nd2_node.y) // 2
                resolved[var] = NodeAt(x, y)
                graph[var] = resolved[var]
                found_one = True

        if found_one:
            resolve()

    resolve()

    shovel = resolved["SHOVEL"]
    return (shovel.x, shovel.y)


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 7: Lava Flows")
assert time_it(p1, "p1", "data/07_sample.txt") == (10185, 13797)
assert time_it(p1, "p1", "data/07_input.txt") == 1352
# assert time_it(p2, "p2", "data/07_sample.txt") == (34, 55)
# assert time_it(p2, "p2", "data/07_input.txt") == (34, 55)
