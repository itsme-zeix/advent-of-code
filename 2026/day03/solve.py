def read_and_parse(path_str: str):
    with open(path_str, "r") as f:
        return f.read().splitlines()


def is_square(r, c, matrix, offset):
    bottom = r + offset
    right = c + offset
    return (
        matrix[r][c] == "#"
        and matrix[r][right] == "#"
        and matrix[bottom][c] == "#"
        and matrix[bottom][right] == "#"
    )


def part1():
    """
    For each cell, expand outwards (right + down) to check for square
    - O(nm * min(n, m)) = O(nm^2) when n >= m
    """
    mat = read_and_parse("input.txt")
    rows = len(mat)
    cols = len(mat[0])

    square_count = 0
    for r in range(rows):
        for c in range(cols):
            offsets_in_range = min(rows - r, cols - c)
            for offset in range(1, offsets_in_range):
                if is_square(r, c, mat, offset):
                    square_count += 1

    return square_count


def part2():
    """
    Extract all the trees, then for each pair, look for other 2 possible coordinates only
    in "1 direction" (such as by walking clockwise) that would form a square for us.
    O(nm + T^2) where T is number of trees.
    """
    mat = read_and_parse("input.txt")
    rows = len(mat)
    cols = len(mat[0])
    trees = {(r, c) for r in range(rows) for c in range(cols) if mat[r][c] == "#"}

    squares = 0
    for r1, c1 in trees:
        for r2, c2 in trees:
            if r1 == r2 and c1 == c2:
                continue

            dr = r2 - r1
            dc = c2 - c1
            candidate1 = (r1 + dc, c1 - dr)
            candidate2 = (r2 + dc, c2 - dr)
            if candidate1 in trees and candidate2 in trees:
                squares += 1

    # Each square is counted once from every edge
    if squares % 4 != 0:
        raise ValueError
    return squares // 4


print(part1())
print(part2())
