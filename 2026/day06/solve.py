from collections import defaultdict, deque
from z3 import Abs, Solver, Int, sat


def read_and_parse(file_name):
    with open(file_name, "r") as f:
        lines = f.readlines()
    adj_mat = defaultdict(set)
    for line in lines:
        line = line.strip()
        source, targets_str = line.split("-")
        for target in targets_str.split(","):
            adj_mat[int(source)].add(int(target))
            adj_mat[int(target)].add(int(source))
    return adj_mat


def part1():
    adj_mat = read_and_parse("input.txt")

    # From a list, we walk inwards and remove those with only 3 connections
    while len(adj_mat) > 1:
        to_remove = [
            node for node, neighbours in adj_mat.items() if len(neighbours) != 4
        ]
        for node in to_remove:
            for neighbour in adj_mat.pop(node):
                if neighbour in adj_mat:
                    adj_mat[neighbour].discard(node)

    return adj_mat.keys()


def bfs(start, end, adj_mat):
    q = deque([(start, 0)])
    visited = set()
    while q:
        node, dist = q.popleft()
        if node == end:
            return dist
        for nb in adj_mat[node]:
            if nb in visited:
                continue
            q.append((nb, dist + 1))
            visited.add(nb)
    raise ValueError("BFS failed to find valid path")


def part2():
    # fah... by far the hardest qn so far

    # What if we find distance from 1,2,3 then triangulate?
    # BFS from 1,2,3 then using distance, we triangulate the coordinate by solving linear eqn
    adj_mat = read_and_parse("input.txt")

    # Use manhattan distance (|y2 - y1| + |x2 - x1| = dist) and do linalg.
    coords_and_dists = {
        1: (47, 30, bfs(1, 2026, adj_mat)),
        2: (29, 59, bfs(2, 2026, adj_mat)),
        3: (56, 35, bfs(3, 2026, adj_mat)),
    }

    # Linalg
    x = Int("x")
    y = Int("y")
    solver = Solver()
    for _, (x1, y1, dist) in coords_and_dists.items():
        solver.add(Abs(x - x1) + Abs(y - y1) == dist)

    # Turns out 3 eqns wasn't enough to solve for a single solution, so we need another eqn
    corners = [k for k, nb in adj_mat.items() if len(nb) == 2]

    """
    Joining the below 2 equations will give us the the equation in point 3:
    1. dist(corner, 2026) = (cx - x) + (cx - y)
    2. dist(corner, light 1) = (cx - 47) + (cy - 59)
    3. dist(2026, light 1) = (x - 47) + (y - 59)
                          = dist(corner, light 1) - dist(corner, 2026)

    This will give us our 4th equation to solve the simultaneous equation.
    """
    corner = corners[0]
    diff = bfs(corner, 1, adj_mat) - bfs(corner, 2026, adj_mat)
    x1, y1, _ = coords_and_dists[1]
    solver.add(x - x1 + y - y1 == diff)

    if solver.check() == sat:
        model = solver.model()
        return {model[x]}, {model[y]}
    else:
        raise ValueError("No solution.")


print(part1())
print(part2())
