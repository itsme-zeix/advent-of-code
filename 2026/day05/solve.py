import itertools
from collections import deque


def read_and_parse(file_name):
    with open(file_name, "r") as f:
        instructions = f.read().split()
        return [inst[1:-1] for inst in instructions]


def handle_op(op, curr) -> str:
    if not op:
        return curr
    if op[0] == "*" and len(op) > 1:
        return str(int(curr) * int(op[1:]))
    elif op[0] == "/" and len(op) > 1:
        return str(int(curr) // int(op[1:]))
    elif op.isdigit():
        return str(int(op)) if curr == "0" else curr + op
    elif op[1:-1] == "->":
        return curr.replace(op[0], op[-1])
    elif op == "oct":
        return oct(int(curr))[2:]
    elif op == "bksp":
        return "0" if len(curr) == 1 else curr[:-1]
    else:
        raise ValueError(f"Received unexpected instruction: [{op}]")


def part1():
    instructions = read_and_parse("input.txt")
    candidates = itertools.product(instructions, repeat=3)
    generated = set()
    for operations in candidates:
        curr = "0"
        for op in operations:
            curr = handle_op(op, curr)
        generated.add(int(curr))

    return sum(generated)


def part2():
    instructions = read_and_parse("input.txt")

    q = deque(["0"])
    seen = {"0"}
    while q:
        num = q.popleft()
        for op in instructions:
            new = handle_op(op, num)
            if new in seen or int(new) > 9999:
                continue
            seen.add(new)
            q.append(new)

    return sum(map(int, seen))


print(part1())
print(part2())
