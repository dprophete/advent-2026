#!/usr/bin/env python

from dataclasses import dataclass

from z3 import ArithRef, ModelRef, RatNumRef, Real, Solver, sat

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
        return NodeAt(var, x, y)

    # B is +17,-161 from A
    elif words[3] == "from":
        dx, dy = words[2].split(",")
        dx = int(dx)
        dy = int(dy)
        var = words[0]
        src = words[4]
        return NodeFrom(var, dx, dy, src)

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


def p1(content: str) -> Point:
    nodes = parse_content(content)
    resolved: dict[str, Point] = {}

    while True:
        remaining_nodes: list[Node] = []

        for node in nodes:
            if isinstance(node, NodeAt):
                resolved[node.var] = (node.x, node.y)

            elif isinstance(node, NodeFrom) and node.src in resolved:
                (x_src, y_src) = resolved[node.src]
                resolved[node.var] = (x_src + node.dx, y_src + node.dy)

            elif (
                isinstance(node, NodeBetween)
                and node.nd1 in resolved
                and node.nd2 in resolved
            ):
                # we can resolve var
                (x1, y1) = resolved[node.nd1]
                (x2, y2) = resolved[node.nd2]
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


def p2(solve_for: str):
    def inner(content: str) -> Point:
        nodes = parse_content(content)

        # find all vars
        all_node_names: set[str] = set()
        for node in nodes:
            if isinstance(node, NodeAt):
                all_node_names.add(node.var)
            elif isinstance(node, NodeFrom):
                all_node_names.add(node.var)
                all_node_names.add(node.src)
            elif isinstance(node, NodeBetween):
                all_node_names.add(node.var)
                all_node_names.add(node.nd1)
                all_node_names.add(node.nd2)

        # m[v] can be many things (func, vector, None...): narrow it to a rational value,
        # then make sure it's a whole number
        def int_value(m: ModelRef, v: ArithRef) -> int:
            val = m[v]
            assert isinstance(val, RatNumRef)
            frac = val.as_fraction()
            if frac.denominator != 1:
                raise ValueError(f"{v} is not an integer: {frac}")
            return frac.numerator

        # one (x, y) pair of z3 reals per node name.
        # Reals, not Ints: some intermediate points sit on half coordinates, and
        # forcing them to be ints (or rounding the midpoint) makes the system
        # unsat or leaves it underdetermined.
        xs = {name: Real(f"x_{name}") for name in all_node_names}
        ys = {name: Real(f"y_{name}") for name in all_node_names}

        s = Solver()
        for node in nodes:
            if isinstance(node, NodeAt):
                s.add(xs[node.var] == node.x, ys[node.var] == node.y)
            elif isinstance(node, NodeFrom):
                s.add(
                    xs[node.var] == xs[node.src] + node.dx,
                    ys[node.var] == ys[node.src] + node.dy,
                )
            elif isinstance(node, NodeBetween):
                # exact midpoint, written without division
                s.add(
                    2 * xs[node.var] == xs[node.nd1] + xs[node.nd2],
                    2 * ys[node.var] == ys[node.nd1] + ys[node.nd2],
                )
            else:
                raise ValueError(f"Unknown node type: {node}")

        if s.check() != sat:
            raise ValueError("no solution")

        m = s.model()
        return (int_value(m, xs[solve_for]), int_value(m, ys[solve_for]))

    return inner


# --------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------

pp_day("Day 7: Lava Flows")
assert time_it(p1, "p1", "data/07_sample.txt") == (10185, 13797)
assert time_it(p1, "p1", "data/07_input.txt") == (18360, 14915)
assert time_it(p2("SHOVEL"), "p2 - SHOVEL", "data/07_sample.txt") == (10185, 13797)
assert time_it(p2("SHOVEL"), "p2 - SHOVEL", "data/07_input.txt") == (18360, 14915)
assert time_it(p2("X"), "p2 - X", "data/07_input.txt") == (16807, 12500)
