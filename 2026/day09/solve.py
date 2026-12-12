import sys


def read_and_parse(file_name):
    with open(file_name, "r") as f:
        lines = f.readlines()
    return [list(line.strip()) for line in lines]


def pprint_matrix(mat):
    for row in mat:
        print("".join(row))


LEFT = {"-", "7", "J"}
RIGHT = {"-", "F", "L"}
ABOVE = {"|", "L", "J"}
BELOW = {"|", "F", "7"}
SYMBOLS = LEFT | RIGHT | ABOVE | BELOW
DIR_TO_SYMBOLS = {
    (1, 0): BELOW,  # bottom
    (-1, 0): ABOVE,  # top
    (0, 1): RIGHT,  # right
    (0, -1): LEFT,  # left
}
SYMBOL_TO_DIRS = {
    symbol: [
        direction for direction, symbols in DIR_TO_SYMBOLS.items() if symbol in symbols
    ]
    for symbol in SYMBOLS
}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def infer_strict(r, c, mat):
    """
    Check if each side is occupied:
    - If out of bounds: Eliminate symbols pointing to side
    - If side has symbol not facing us: Eliminate symbols pointing to side
    - If side has symbol facing us: Use AND to force-select symbol pointing to that side
    """
    candidates = SYMBOLS.copy()
    for (dr, dc), cand_sym in DIR_TO_SYMBOLS.items():
        nr, nc = r + dr, c + dc
        in_bounds = 0 <= nr < len(mat) and 0 <= nc < len(mat[0])
        neighbour = mat[nr][nc] if in_bounds else "#"
        # connects back to us
        opposite_dir_symbols = DIR_TO_SYMBOLS[(-dr, -dc)]

        if neighbour == ".":
            continue
        elif neighbour in opposite_dir_symbols:
            # Allow our symbol to also point back to it to form a closed loop
            # Use AND to avoid adding back excluded symbols.
            candidates &= cand_sym
        else:
            # Not possible candidate because it is pointing to a wall or symbol that is pointing
            # in opposite dir.
            candidates -= cand_sym

    # If more than 1 possibility, return "." first.
    return next(iter(candidates)) if len(candidates) == 1 else "."


def forced_fill(mat, cells_to_check):
    # Passed in cells_to_check as an optimization to avoid full matrix scans
    filled = []
    while cells_to_check:
        r, c = cells_to_check.pop()
        in_bounds = 0 <= r < len(mat) and 0 <= c < len(mat[0])
        if not in_bounds or mat[r][c] != ".":
            continue
        symbol = infer_strict(r, c, mat)
        if symbol == ".":
            continue
        mat[r][c] = symbol
        filled.append((r, c))
        cells_to_check.extend((r + dr, c + dc) for dr, dc in DIR_TO_SYMBOLS)
    return filled


def calculate_cost(mat):
    total_cost = 0
    for r, row in enumerate(mat):
        for c, ch in enumerate(row):
            if ch not in COST:
                continue
            mult = 1 + r + 1000 * c
            total_cost += COST[ch] * mult
    return total_cost


def part1():
    mat = read_and_parse("input.txt")

    # Populate matrix
    forced_fill(mat, [(r, c) for r in range(len(mat)) for c in range(len(mat[0]))])

    #  pprint_matrix(mat)
    return calculate_cost(mat)


def infer_lenient(r, c, mat):
    """
    Same as `infer_strict` but returns all candidates.
    """
    candidates = SYMBOLS.copy()
    for (dr, dc), cand_sym in DIR_TO_SYMBOLS.items():
        nr, nc = r + dr, c + dc
        in_bounds = 0 <= nr < len(mat) and 0 <= nc < len(mat[0])
        neighbour = mat[nr][nc] if in_bounds else "#"
        opposite_dir_symbols = DIR_TO_SYMBOLS[(-dr, -dc)]

        if neighbour == ".":
            continue
        elif neighbour in opposite_dir_symbols:
            candidates &= cand_sym
        else:
            candidates -= cand_sym

    return candidates


def is_single_closed_loop(mat, must_be_trace):
    # dfs
    stack = [must_be_trace[0]]
    visited = {must_be_trace[0]}
    while stack:
        r, c = stack.pop()
        for dr, dc in SYMBOL_TO_DIRS[mat[r][c]]:
            nr, nc = r + dr, c + dc
            if (nr, nc) not in visited:
                stack.append((nr, nc))
                visited.add((nr, nc))

    return len(visited) == len(must_be_trace)


def has_dead_neighbour(r, c, mat):
    # Used for pruning. Check if a neighbour has 0 possible results such as
    # forever being stuck as '.'
    for dr, dc in DIR_TO_SYMBOLS:
        nr, nc = r + dr, c + dc
        in_bounds = 0 <= nr < len(mat) and 0 <= nc < len(mat[0])
        if in_bounds and mat[nr][nc] == "." and not infer_lenient(nr, nc, mat):
            return True
    return False


def is_mini_loop(ori_r, ori_c, mat, total_num_traces):
    # Used for pruning. Search for mini loops that would prevent the full big loop.
    prev_r, prev_c = None, None
    r, c = ori_r, ori_c
    length = 0
    while True:
        sym = mat[r][c]
        (dr1, dc1), (dr2, dc2) = SYMBOL_TO_DIRS[sym]

        # Make sure we don't walk backwards
        nr, nc = r + dr1, c + dc1
        if (nr, nc) == (prev_r, prev_c):
            nr, nc = r + dr2, c + dc2

        length += 1

        if mat[nr][nc] == ".":
            return False

        # loop found
        if (nr, nc) == (ori_r, ori_c):
            return length < total_num_traces

        prev_r, prev_c = r, c
        r, c = nr, nc


def part2():
    """
    Backtracking with pruning (too slow without pruning)
    """
    # raise recursion limit for part 2
    sys.setrecursionlimit(20000)

    # Populate matrix just like part 1
    mat = read_and_parse("input.txt")
    forced_fill(mat, [(r, c) for r in range(len(mat)) for c in range(len(mat[0]))])

    rows = len(mat)
    cols = len(mat[0])
    must_be_trace = [
        (r, c) for r, row in enumerate(mat) for c, ch in enumerate(row) if ch != "#"
    ]

    def backtrack(r, c):
        if r == rows:
            return is_single_closed_loop(mat, must_be_trace)

        nr, nc = (r, c + 1) if c + 1 < cols else (r + 1, 0)
        # no need to explore candidates
        if mat[r][c] != ".":
            return backtrack(nr, nc)

        # explore candidates
        for candidate in infer_lenient(r, c, mat):
            mat[r][c] = candidate

            # Run forced-fill from part 1 to reduce search space.
            forced_filled = forced_fill(
                mat, [(r + dr, c + dc) for dr, dc in DIR_TO_SYMBOLS]
            )

            # Early pruning, otherwise too slow
            # 1. Check that neighbouring '.' can have at least 1 solution
            # 2. Check for microloops that prevent one big loop
            is_dead_end = False
            for r1, c1 in [(r, c)] + forced_filled:
                is_dead_end = has_dead_neighbour(r1, c1, mat) or is_mini_loop(
                    r1, c1, mat, len(must_be_trace)
                )
                if is_dead_end:
                    break

            if not is_dead_end and backtrack(nr, nc):
                return True

            # revert state
            for fr, fc in forced_filled:
                mat[fr][fc] = "."

        # revert state
        mat[r][c] = "."
        return False

    backtrack(0, 0)
    # print("===== SOLVED =====")
    # pprint_matrix(mat)
    return calculate_cost(mat)


print(part1())
print(part2())
