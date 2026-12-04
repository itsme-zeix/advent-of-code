from collections import Counter


def read_and_parse(path_str: str):
    with open(path_str, "r") as f:
        lines = f.readlines()
    return list(int(l.strip()) for l in lines)


def part1():
    lines = read_and_parse("input.txt")
    counts = Counter(lines)
    res = 1
    for x, _ in counts.most_common(3):
        res *= x
    return res


def part2():
    lines = read_and_parse("input.txt")
    counts = Counter(lines)
    res = 1
    for x, _ in counts.most_common()[:-4:-1]:
        res *= x
    return res

print(part1())
print(part2())
