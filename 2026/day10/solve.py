import heapq
from collections import deque
from math import prod


def read_and_parse(file_name):
    with open(file_name, "r") as f:
        data = f.read()
    regions = data.split("\n\n")
    return [r.split() for r in regions]


def bfs(ori_r, ori_c, region):
    rows, cols = len(region), len(region[0])
    q = deque([(ori_r, ori_c, 0)])
    visited = {(ori_r, ori_c)}
    res = {}

    while q:
        r, c, dist = q.popleft()
        if region[r][c] == "S":
            res[(r, c)] = dist

        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = r + dr, c + dc
            if (
                not (0 <= nr < rows and 0 <= nc < cols)
                or (nr, nc) in visited
                or region[nr][nc] == "#"
            ):
                continue
            visited.add((nr, nc))
            q.append((nr, nc, dist + 1))

    return res


def solve_region_part1(region):
    rows, cols = len(region), len(region[0])
    start_positions = []
    shelters = set()
    for r in range(rows):
        for c in range(cols):
            match region[r][c]:
                case "@":
                    start_positions.append((r, c))
                case "S":
                    shelters.add((r, c))

    # BFS from each starting point to all destinations
    distances_by_source = {(r, c): bfs(r, c, region) for r, c in start_positions}

    # Check valid permutations to get best score. DP looks optimal here.
    # Set of used shelters: best score. Could be optimized by storing used shelters as a bitmask
    dp = {frozenset(): 0}
    for source, distance_map in distances_by_source.items():
        new_dp = {}
        for shelter, distance in distance_map.items():
            for used_shelters, cost in dp.items():
                if shelter in used_shelters:
                    continue
                new_used_shelter = frozenset(used_shelters | {shelter})
                new_dp[new_used_shelter] = min(
                    new_dp.get(new_used_shelter, float("inf")), cost + distance
                )
        dp = new_dp

    return dp[frozenset(shelters)]


def part1():
    """
    Find shortest path from each robot to each shelter.
    Pick the lowest sum such that no robots share a shelter.
    """
    regions = read_and_parse("input.txt")
    return prod(solve_region_part1(r) for r in regions)


def modified_bfs(start_positions, region):
    """
    Unfortunately too slow on the real input. Modified to do the "simultaneous moves".
    """
    rows, cols = len(region), len(region[0])
    start_positions = tuple(start_positions)

    # State: (move_count, ((r1, c1), (r2, c2), ...))
    q = deque([(0, start_positions)])
    visited = {start_positions}

    while q:
        moves, positions = q.popleft()

        # Check if all robots are inside shelter
        if all(region[r][c] == "S" for (r, c) in positions):
            return moves

        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            new_positions = []
            for r, c in positions:
                nr, nc = r + dr, c + dc
                if not (0 <= nr < rows and 0 <= nc < cols) or region[nr][nc] == "#":
                    new_positions.append((r, c))
                else:
                    new_positions.append((nr, nc))

            # Ensure that none of the robots are on the same cell
            if len(set(new_positions)) != len(new_positions):
                continue

            new_positions = tuple(new_positions)
            if new_positions in visited:
                continue
            q.append((moves + 1, new_positions))
            visited.add(new_positions)

    raise ValueError("No solution")


def a_star(start_positions, region):
    rows, cols = len(region), len(region[0])
    start_positions = tuple(start_positions)

    # Compute admissible heuristic (never overestimates).
    # Distance from each cell to the nearest shelter to be used for heuristic.
    # BFS all positions and take the min.
    min_dist_by_pos = {
        (r, c): min(bfs(r, c, region).values())
        for r in range(rows)
        for c in range(cols)
        if region[r][c] != "#"
    }

    def h(positions):
        return max(min_dist_by_pos[(r, c)] for (r, c) in positions)

    # Heap contains [(A* cost = moves + h, moves, state), ...]
    heap = [(h(start_positions), 0, start_positions)]
    best = {start_positions: 0}

    while heap:
        _, moves, positions = heapq.heappop(heap)

        if moves > best[positions]:
            continue
        if h(positions) == 0:  # robots are all in a shelter
            return moves

        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            new_positions = []
            for r, c in positions:
                nr, nc = r + dr, c + dc
                if not (0 <= nr < rows and 0 <= nc < cols) or region[nr][nc] == "#":
                    new_positions.append((r, c))
                else:
                    new_positions.append((nr, nc))

            # Ensure that none of the robots are on the same cell
            if len(set(new_positions)) != len(new_positions):
                continue

            new_positions = tuple(new_positions)
            new_moves = moves + 1
            if new_moves >= best.get(new_positions, float("inf")):
                # Skip if no better solution possible from this path
                continue
            best[new_positions] = new_moves
            heapq.heappush(
                heap, (new_moves + h(new_positions), new_moves, new_positions)
            )

    raise ValueError("No solution")


def solve_region_part2(region):
    rows, cols = len(region), len(region[0])
    start_positions = [
        (r, c) for r in range(rows) for c in range(cols) if region[r][c] == "@"
    ]
    # Use A* because BFS is too slow on the real input
    return a_star(start_positions, region)


def part2():
    regions = read_and_parse("input.txt")
    return prod(solve_region_part2(r) for r in regions)


print(part1())
print(part2())
