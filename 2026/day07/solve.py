import re
import time
from collections import defaultdict
from enum import StrEnum, auto
from z3 import Solver, Real, sat


class Instruction(StrEnum):
    ABSOLUTE = auto()
    RELATIVE = auto()
    BETWEEN = auto()


LOCATION = r"([A-Z]+)"
COORD = r"([+-]?\d+)"
PATTERNS = {
    Instruction.ABSOLUTE: re.compile(rf"^{LOCATION} is at {COORD},{COORD}$"),
    Instruction.RELATIVE: re.compile(
        rf"^{LOCATION} is {COORD},{COORD} from {LOCATION}$"
    ),
    Instruction.BETWEEN: re.compile(
        rf"^{LOCATION} is between {LOCATION} and {LOCATION}$"
    ),
}


def read_and_parse(file_name):
    with open(file_name, "r") as f:
        lines = f.readlines()

    absolute = {}
    relative = defaultdict(dict)
    between = defaultdict(list)
    for line in lines:
        for kind, pattern in PATTERNS.items():
            match = pattern.match(line)
            if not match:
                continue
            groups = match.groups()
            match kind:
                case Instruction.ABSOLUTE:
                    loc, x, y = groups
                    x, y = int(x), int(y)
                    absolute[loc] = (x, y)
                case Instruction.RELATIVE:
                    loc1, dx, dy, loc2 = groups
                    dx, dy = int(dx), int(dy)
                    relative[loc1][loc2] = (dx, dy)
                    relative[loc2][loc1] = (-dx, -dy)
                case Instruction.BETWEEN:
                    loc1, loc2, loc3 = groups
                    between[loc1].append((loc2, loc3))

    return (absolute, relative, between)


def part1():
    absolute, relative, between = read_and_parse("input.txt")

    def resolve(dest):
        # Initially built recursive DFS, but it was a pain to handle C->D->C cases.
        # So I'm just building the entire graph
        while dest not in absolute:
            for name, neighbours in relative.items():
                if name in absolute:
                    continue
                for neighbour, (dx, dy) in neighbours.items():
                    if neighbour in absolute:
                        x, y = absolute[neighbour]
                        absolute[name] = (x + dx, y + dy)
                        break

            for name, parents in between.items():
                for a, b in parents:
                    if name not in absolute and a in absolute and b in absolute:
                        x1, y1 = absolute[a]
                        x2, y2 = absolute[b]
                        absolute[name] = (x1 + x2) // 2, (y1 + y2) // 2
                    # Use `between` "backwards" (wasn't actl needed for p1 but i tried this for p2)
                    elif a not in absolute and name in absolute and b in absolute:
                        # diff from b to name is the same as diff from name to a.
                        nx, ny = absolute[name]
                        bx, by = absolute[b]
                        dx, dy = nx - bx, ny - by
                        absolute[a] = nx + dx, ny + dy
                    elif b not in absolute and a in absolute and name in absolute:
                        nx, ny = absolute[name]
                        ax, ay = absolute[a]
                        dx, dy = nx - ax, ny - ay
                        absolute[b] = nx + dx, ny + dy

        return absolute[dest]

    return resolve("SHOVEL")


def part2():
    # Part 1 solution misses out on certain derived behaviour:
    # 1. Suppose O is (0, 0).
    # 2. A is (+3, 0) from B.
    # 3. B is between A and O
    # From this, we can derive where is A and B via linalg, but part1 sol does not solve
    # this as each step requires that there is only 1 unknown.
    absolute, relative, between = read_and_parse("input.txt")
    solver = Solver()
    for name, (x, y) in absolute.items():
        nx = Real(f"{name}_x")
        ny = Real(f"{name}_y")
        solver.add(nx == x)
        solver.add(ny == y)

    for name, neighbours in relative.items():
        nx = Real(f"{name}_x")
        ny = Real(f"{name}_y")
        for nb, (dx, dy) in neighbours.items():
            nb_x = Real(f"{nb}_x")
            nb_y = Real(f"{nb}_y")
            solver.add(nx == nb_x + dx)
            solver.add(ny == nb_y + dy)

    for name, parent_pairs in between.items():
        nx = Real(f"{name}_x")
        ny = Real(f"{name}_y")
        for a, b in parent_pairs:
            ax = Real(f"{a}_x")
            ay = Real(f"{a}_y")
            bx = Real(f"{b}_x")
            by = Real(f"{b}_y")
            solver.add(nx - bx == ax - nx)
            solver.add(ny - by == ay - ny)

    print("Checking satisifability...")
    if solver.check() == sat:
        print("Problem satisifable. Solving...")
        model = solver.model()
        return model[Real("X_x")], model[Real("X_y")]
    else:
        raise ValueError("No solution.")


print(part1())
print(part2())
