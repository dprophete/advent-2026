#!/usr/bin/env python

from dataclasses import dataclass

from utils import pp_day, time_it

Point = tuple[int, int]


@dataclass
class NodeAt:
    var: str
    x: int
    y: int


@dataclass
class NodeFrom:
    var: str
    dx: int
    dy: int
    src: str


@dataclass
class NodeBetween:
    var: str
    nd1: str
    nd2: str


type Node = NodeAt | NodeFrom | NodeBetween

Graph = list[Node]

# --------------------------------------------------------------------------------
# p1
# --------------------------------------------------------------------------------


def parse_content(content: str) -> Graph:
    graph: Graph = []
    for line in content.splitlines():
        words = line.split(" ")

        # E is at 10379,13888
        if words[2] == "at":
            x, y = words[3].split(",")
            x = int(x)
            y = int(y)
            var = words[0]
            graph.append(NodeAt(var, x, y))
            continue

        # B is +17,-161 from A
        if words[3] == "from":
            dx, dy = words[2].split(",")
            dx = int(dx)
            dy = int(dy)
            var = words[0]
            src = words[4]
            graph.append(NodeFrom(var, dx, dy, src))
            continue

        # D is between E and B
        if words[2] == "between":
            var = words[0]
            var1 = words[3]
            var2 = words[5]
            graph.append(NodeBetween(var, var1, var2))

    return graph


def p1(content: str) -> Point:
    (graph) = parse_content(content)
    resolved: dict[str, Point] = {}

    def resolve(graph: Graph) -> None:
        found_one = False

        graph2: list[Node] = []

        for node in graph:
            found = False

            if isinstance(node, NodeAt):
                resolved[node.var] = (node.x, node.y)
                print(f"[DDA] day07:: solved {node.var} -> {resolved[node.var]}")
                found = True

            if isinstance(node, NodeFrom):
                # var -- src
                if node.src in resolved:
                    (x_src, y_src) = resolved[node.src]
                    resolved[node.var] = (x_src + node.dx, y_src + node.dy)
                    print(f"[DDA] day07:: solved {node.var} -> {resolved[node.var]}")
                    found = True

                if node.var in resolved:
                    (x_var, y_var) = resolved[node.var]
                    resolved[node.src] = (x_var - node.dx, y_var - node.dy)
                    print(f"[DDA] day07:: solved {node.src} -> {resolved[node.src]}")
                    found = True

            if isinstance(node, NodeBetween):
                # nd1 -- var -- nd2
                # 10  -- 25  -- 40
                if node.nd1 in resolved and node.nd2 in resolved:
                    # we can resolve var
                    (x1, y1) = resolved[node.nd1]
                    (x2, y2) = resolved[node.nd2]
                    resolved[node.var] = ((x1 + x2) // 2, (y1 + y2) // 2)
                    print(f"[DDA] day07:: solved {node.var} -> {resolved[node.var]}")
                    found = True

                if node.nd1 in resolved and node.var in resolved:
                    # we can resolve nd2
                    (x1, y1) = resolved[node.nd1]
                    (x_var, y_var) = resolved[node.var]
                    resolved[node.nd2] = (x_var + (x_var - x1), y_var + (y_var - y1))
                    print(f"[DDA] day07:: solved {node.nd2} -> {resolved[node.nd2]}")
                    found = True

                if node.nd2 in resolved and node.var in resolved:
                    # we can resolve nd1
                    (x2, y2) = resolved[node.nd2]
                    (x_var, y_var) = resolved[node.var]
                    resolved[node.nd1] = (x_var - (x2 - x_var), y_var - (y2 - y_var))
                    print(f"[DDA] day07:: solved {node.nd1} -> {resolved[node.nd1]}")
                    found = True

            if found:
                found_one = True
            else:
                graph2.append(node)

        if found_one:
            resolve(graph2)
        else:
            for node in graph2:
                print(f"[DDA] day07:: unresolved {node}")

    resolve(graph)
    # xx = resolved["X"]
    # print(f"[DDA] day07::xx {xx}")
    return resolved["SHOVEL"]


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 7: Lava Flows")
assert time_it(p1, "p1", "data/07_sample.txt") == (10185, 13797)
assert time_it(p1, "p1", "data/07_input.txt") == (18360, 14915)
# assert time_it(p2, "p2", "data/07_sample.txt") == (34, 55)
# assert time_it(p2, "p2", "data/07_input.txt") == (34, 55)
