def read_and_parse(path_str: str):
    with open(path_str, "r") as f:
        return f.read().splitlines()


def build_stamp(line, stamp_length):
    stamp = [None] * stamp_length

    for i, ch in enumerate(line):
        if ch == "?":
            continue
        j = i % stamp_length  # index within stamp
        if stamp[j] is None:
            stamp[j] = ch
        elif ch != stamp[j]:
            return False

    return True


def shortest_stamp_length(line):
    for length in range(1, len(line) + 1):
        if build_stamp(line, length):
            return length
    return 0


def part1():
    """
    Find the shortest reusable pattern.

    For a str of length n, try stamp lengths in increasing length from 1 to n.
    For each length, slice up the big str to strs of that length, then walk
    each one to build the "stamp", aborting on conflict.
    ^ ended up walking the big str and using modulo, but it is the same logic

    Each scan walks each char once and thus takes O(n). Given that there are n scans,
    time complexity is O(n^2).
    """

    lines = read_and_parse("input.txt")
    return sum(shortest_stamp_length(line) for line in lines)


def part2():
    lines = read_and_parse("input.txt")
    line = "".join(line.strip() for line in lines)
    return shortest_stamp_length(line)


print(part1())
print(part2())
