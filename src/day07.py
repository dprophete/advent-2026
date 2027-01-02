#!/usr/bin/env python

from dataclasses import dataclass

from utils import pp_day, time_it

type Point2 = tuple[float, float]
from collections import defaultdict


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
    # left -- var -- right
    var: str
    left: str
    right: str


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

        # D is between E and B
        elif words[2] == "between":
            # var1 --- var --- var2
            var = words[0]
            var1 = words[3]
            var2 = words[5]
            nodes.append(NodeBetween(var, var1, var2))

        else:
            raise ValueError(f"Unknown line: {line}")

    return nodes


def p2(solve_for: str):
    def inner(content: str) -> Point2:
        nodes = parse_content2(content)
        resolved: dict[str, Point2] = {}
        all_node_keys: set[str] = set()
        for node in nodes:
            if isinstance(node, NodeAt):
                all_node_keys.add(node.var)
            elif isinstance(node, NodeFrom):
                all_node_keys.add(node.var)
                all_node_keys.add(node.src)
            elif isinstance(node, NodeBetween):
                all_node_keys.add(node.var)
                all_node_keys.add(node.left)
                all_node_keys.add(node.right)

        candidates: dict[
            str, set[str]
        ] = {}  # for all the nodes which are in the same pos, we will keep track of one of them as the representative of the group

        def get_representative(node_name: str) -> str:
            for k, v in candidates.items():
                if node_name in v:
                    return k
            return node_name

        def get_candidates(node_name: str) -> set[str]:
            return candidates.get(node_name, {node_name})

        def merge_candidates(node1: str, node2: str):
            rep1 = get_representative(node1)
            rep2 = get_representative(node2)
            if rep1 < rep2:
                # merge the two groups
                s1 = get_candidates(rep1)
                s2 = get_candidates(rep2)
                candidates[rep1] = s1
                candidates[rep2] = s2
                s1.update(s2)
                del candidates[rep2]
                # let's see if one of the representatives is in resolved
                for node in s1:
                    if node in resolved:
                        for node_ in s1:
                            resolved[node_] = resolved[node]
                        break

            elif rep2 < rep1:
                # merge the two groups
                s1 = get_candidates(rep1)
                s2 = get_candidates(rep2)
                candidates[rep1] = s1
                candidates[rep2] = s2
                s2.update(s1)
                del candidates[rep1]
                for node in s2:
                    if node in resolved:
                        for node_ in s2:
                            resolved[node_] = resolved[node]
                        break
            else:
                # they are already in the same group
                pass

        def combine_reps(
            left_rep: str,
            middle_rep: str,
            right_rep: str,
            other_left_rep: str,
            other_middle_rep: str,
            other_right_rep: str,
        ):
            if (
                left_rep != other_left_rep
                and middle_rep == other_middle_rep
                and right_rep == other_right_rep
            ):
                merge_candidates(left_rep, other_left_rep)
            if (
                left_rep == other_left_rep
                and middle_rep != other_middle_rep
                and right_rep == other_right_rep
            ):
                merge_candidates(middle_rep, other_middle_rep)
            if (
                left_rep == other_left_rep
                and middle_rep == other_middle_rep
                and right_rep != other_right_rep
            ):
                merge_candidates(right_rep, other_right_rep)

        def set_resolved(node_name: str, pos: Point2):
            rep = get_representative(node_name)
            if rep in candidates:
                # we have a group of nodes which are in the same pos -> we will set all of them to the same pos
                for node in candidates[rep]:
                    resolved[node] = pos
            else:
                resolved[node_name] = pos

        def recompute_candidates():
            # first, build pos -> nodes in that pos
            all_pos: defaultdict[Point2, set[str]] = defaultdict(set)
            candidates.clear()
            for node_name, pos in resolved.items():
                all_pos[pos].add(node_name)

            # group all the nodes which are in the same pos
            for p, vars in all_pos.items():
                if len(vars) > 1:
                    # we have multiple vars in the same pos -> we will keep track of one of them as the representative of the group
                    rep = min(vars)
                    candidates[rep] = vars

            # let's see if we can merge a few NodeBetween, NodeLeft, NodeRight nodes
            for node in nodes:
                if isinstance(node, NodeBetween):
                    # left -- var -- right
                    left_rep = get_representative(node.left)
                    var_rep = get_representative(node.var)
                    right_rep = get_representative(node.right)
                    if (
                        left_rep == var_rep
                        or var_rep == right_rep
                        or right_rep == left_rep
                    ):
                        print(f"[DDA] day07:: --------m1")
                        merge_candidates(left_rep, var_rep)
                        merge_candidates(var_rep, right_rep)
                    for other_node in nodes:
                        if isinstance(other_node, NodeBetween):
                            other_left_rep = get_representative(other_node.left)
                            other_var_rep = get_representative(other_node.var)
                            other_right_rep = get_representative(other_node.right)
                            combine_reps(
                                left_rep,
                                var_rep,
                                right_rep,
                                other_left_rep,
                                other_var_rep,
                                other_right_rep,
                            )

        recompute_candidates()
        while True:
            nb_resolved_before = len(resolved)
            candidates_before = candidates.copy()
            for node in nodes:
                if isinstance(node, NodeAt) and node.var not in resolved:
                    set_resolved(node.var, node.at)

                elif isinstance(node, NodeFrom):
                    (dx, dy) = node.tx
                    if node.var not in resolved and node.src in resolved:
                        set_resolved(node.var, add(resolved[node.src], (dx, dy)))
                    if node.var in resolved and node.src not in resolved:
                        set_resolved(
                            node.src,
                            add(resolved[node.var], (-dx, -dy)),
                        )

                elif isinstance(node, NodeBetween):
                    # left -- var -- right
                    if (
                        node.left in resolved
                        and node.var not in resolved
                        and node.right in resolved
                    ):
                        (x1, y1) = resolved[node.left]
                        (x2, y2) = resolved[node.right]
                        set_resolved(
                            node.var,
                            (
                                (x1 + x2) / 2,
                                (y1 + y2) / 2,
                            ),
                        )
                    if (
                        node.left not in resolved
                        and node.var in resolved
                        and node.right in resolved
                    ):
                        (x1, y1) = resolved[node.var]
                        (x2, y2) = resolved[node.right]
                        set_resolved(
                            node.left,
                            (
                                (x1 - (x2 - x1)),
                                (y1 - (y2 - y1)),
                            ),
                        )
                    if (
                        node.left in resolved
                        and node.var in resolved
                        and node.right not in resolved
                    ):
                        (x1, y1) = resolved[node.var]
                        (x2, y2) = resolved[node.left]
                        set_resolved(
                            node.right,
                            (
                                (x2 + (x2 - x1)),
                                (y2 + (y2 - y1)),
                            ),
                        )

            recompute_candidates()

            nb_resolved_after = len(resolved)
            print(
                f"[DDA] day07:: nb_resolved_after {nb_resolved_after}, nb_resolved_before {nb_resolved_before}"
            )
            if nb_resolved_after == nb_resolved_before:
                # we resolved all the nodes -> we are done then
                break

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

# nb_resolved 389 out of 891 (unresolved: 502)
