#!/usr/bin/env python

from dataclasses import dataclass

from utils import pp_day, time_it

type Point2 = tuple[float, float]


def add(p1: Point2, p2: Point2) -> Point2:
    return (p1[0] + p2[0], p1[1] + p2[1])


@dataclass
class NodeAt:
    var: str
    at: Point2


@dataclass
class NodeFrom:
    var: str
    tx: Point2
    src: str


@dataclass
class NodeBetween:
    var: str
    left: str
    right: str


@dataclass
class NodeLeft:
    var: str
    middle: str
    right: str


@dataclass
class NodeRight:
    var: str
    middle: str
    left: str


type Node = NodeAt | NodeFrom | NodeBetween | NodeLeft | NodeRight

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


def p1(content: str) -> Point2:
    nodes = parse_content(content)
    resolved: dict[str, Point2] = {}

    while True:
        remaining_nodes: list[Node] = []

        for node in nodes:
            if isinstance(node, NodeAt):
                resolved[node.var] = node.at

            elif isinstance(node, NodeFrom) and node.src in resolved:
                resolved[node.var] = add(resolved[node.src], node.tx)

            elif (
                isinstance(node, NodeBetween)
                and node.left in resolved
                and node.right in resolved
            ):
                # we can resolve var
                (x1, y1) = resolved[node.left]
                (x2, y2) = resolved[node.right]
                resolved[node.var] = ((x1 + x2) // 2, (y1 + y2) // 2)

            else:
                # node not processed -> we'll process it in the next iteration
                remaining_nodes.append(node)

        if remaining_nodes == nodes:
            # we didn't process anything -> we are done then
            break
        else:
            nodes = remaining_nodes

    return resolved["SHOVEL"]


# --------------------------------------------------------------------------------
# p2
# --------------------------------------------------------------------------------


def parse_content2(content: str) -> list[Node]:
    nodes: list[Node] = []
    for line in content.splitlines():
        words = line.split(" ")

        # E is at 10379,13888
        if words[2] == "at":
            x, y = words[3].split(",")
            x = int(x)
            y = int(y)
            var = words[0]
            nodes.append(NodeAt(var, (x, y)))

        # B is +17,-161 from A
        elif words[3] == "from":
            dx, dy = words[2].split(",")
            dx = int(dx)
            dy = int(dy)
            var = words[0]
            src = words[4]
            nodes.append(NodeFrom(var, (dx, dy), src))
            nodes.append(NodeFrom(src, (-dx, -dy), var))

        # D is between E and B
        elif words[2] == "between":
            # var1 --- var --- var2
            var = words[0]
            var1 = words[3]
            var2 = words[5]
            nodes.append(NodeBetween(var, var1, var2))
            nodes.append(NodeLeft(var1, var, var2))
            nodes.append(NodeRight(var2, var, var1))

        else:
            raise ValueError(f"Unknown line: {line}")

    return nodes


def p2(solve_for: str):
    def inner(content: str) -> Point2:
        nodes = parse_content2(content)
        resolved: dict[str, Point2] = {}
        all_node_keys = set(node.var for node in nodes)

        while True:
            remaining_nodes: list[Node] = []

            for node in nodes:
                if isinstance(node, NodeAt):
                    resolved[node.var] = node.at

                elif isinstance(node, NodeFrom) and node.src in resolved:
                    resolved[node.var] = add(resolved[node.src], node.tx)

                elif (
                    isinstance(node, NodeBetween)
                    and node.left in resolved
                    and node.right in resolved
                ):
                    # we can resolve var
                    (x1, y1) = resolved[node.left]
                    (x2, y2) = resolved[node.right]
                    resolved[node.var] = ((x1 + x2) // 2, (y1 + y2) // 2)

                elif (
                    isinstance(node, NodeLeft)
                    and node.middle in resolved
                    and node.right in resolved
                ):
                    # we can resolve var
                    (x1, y1) = resolved[node.middle]
                    (x2, y2) = resolved[node.right]
                    resolved[node.var] = (2 * x1 - x2, 2 * y1 - y2)
                elif (
                    isinstance(node, NodeRight)
                    and node.middle in resolved
                    and node.left in resolved
                ):
                    # we can resolve var
                    (x1, y1) = resolved[node.middle]
                    (x2, y2) = resolved[node.left]
                    resolved[node.var] = (2 * x1 - x2, 2 * y1 - y2)

                else:
                    # node not processed -> we'll process it in the next iteration
                    remaining_nodes.append(node)

            if remaining_nodes == nodes:
                # we didn't process anything -> we are done then
                break
            else:
                nodes = remaining_nodes

        nb_resolved = len(resolved)
        unresolved = all_node_keys - set(resolved.keys())
        if unresolved:
            print(f"[DDA] day07::unresolved {sorted(unresolved)}")
        print(
            f"[DDA] day07::nb_resolved {nb_resolved} out of {len(all_node_keys)} (unresolved: {len(unresolved)})"
        )
        return resolved[solve_for]

    inner.__name__ = f"p2 - {solve_for}"
    return inner


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 7: Lava Flows")
# assert time_it(p1, "data/07_sample.txt") == (10185, 13797)
# assert time_it(p1, "data/07_input.txt") == (18360, 14915)
# assert time_it(p2("SHOVEL"), "data/07_sample.txt") == (10185, 13797)
# assert time_it(p2("SHOVEL"), "data/07_input.txt") == (18360, 14915)
assert time_it(p2("X"), "data/07_input.txt") == (16807, 12500)

# nb_resolved 331 out of 891 (unresolved: 560)
