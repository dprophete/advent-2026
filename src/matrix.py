from dataclasses import dataclass


type Point = tuple[int, int]


UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


def around(p: Point) -> list["Point"]:
    (x, y) = p

    # 123
    # 4 6
    # 678
    return [
        (x - 1, y - 1),
        (x + 0, y - 1),
        (x + 1, y - 1),
        (x - 1, y + 0),
        (x + 1, y + 0),
        (x - 1, y + 1),
        (x + 0, y + 1),
        (x + 1, y + 1),
    ]


def neighboors(p: Point) -> list[Point]:
    (x, y) = p

    #  1
    # 2 3
    #  4
    return [
        (x + 0, y - 1),
        (x - 1, y + 0),
        (x + 1, y + 0),
        (x + 0, y + 1),
    ]


def add(p1: Point, p2: Point) -> Point:
    return (p1[0] + p2[0], p1[1] + p2[1])


@dataclass
class Matrix:
    w: int
    h: int
    mat: list[list[str]]
    char_map: dict[str, str]
    border: str = "%"

    def pp(self):
        print()
        for line in self.mat:
            print("".join([self.char_map.get(c, c) for c in line]))
        print()

    def clone(self) -> "Matrix":
        return Matrix(self.w, self.h, [row[:] for row in self.mat], self.char_map)

    def at(self, p: Point) -> str:
        (x, y) = p
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.mat[y][x]
        return self.border

    def set(self, p: Point, c: str):
        (x, y) = p
        if 0 <= x < self.w and 0 <= y < self.h:
            self.mat[y][x] = c

    def around(self, pos: Point) -> list[str]:
        return [self.at(p) for p in around(pos)]

    def neighboors(self, pos: Point) -> list[str]:
        return [self.at(p) for p in neighboors(pos)]

    def find_all(self, c: str) -> list[Point]:
        return [
            (x, y) for y in range(self.h) for x in range(self.w) if self.mat[y][x] == c
        ]

    def find_first(self, c: str) -> Point | None:
        for x in range(self.w):
            for y in range(self.h):
                if self.mat[y][x] == c:
                    return (x, y)
        return None
