from math import inf


def read_and_parse():
    with open("input.txt", "r") as f:
        lines = f.readlines()

    parsed = []  # list of (sign of acc, operand1, left bound, right bound)
    for line in lines:
        instr, _, cond_raw = line.partition(" if ")
        _, _, l, op, r = instr.split()

        if op == "+":
            sign = 1
            x = int(r)
        else:
            sign = -1
            x = int(l)

        if not cond_raw:
            l, r = -inf, inf
        else:
            _, comparator, y = cond_raw.split()
            y = int(y)
            if comparator == "<":
                l, r = -inf, y - 1
            else:
                l, r = y + 1, inf

        parsed.append((sign, x, l, r))

    return parsed


def part1():
    lines = read_and_parse()
    acc = 2026
    for sign, x, l, r in lines:
        if l <= acc <= r:
            acc = sign * acc + x
    return acc


def part2():
    # Calculate backwards, we want acc that can produce 2026.
    # Use ranges because checking all acc candidates is too slow on the input.
    lines = read_and_parse()
    acc_ranges = [(2026, 2026)]
    for sign, x, l, r in reversed(lines):
        # Undo calc:
        # new_acc = sign * old_acc + x
        # old_acc = (new_acc - x) // sign
        tmp = []
        for a, b in acc_ranges:
            old_a = (a - x) // sign
            old_b = (b - x) // sign
            if old_a > old_b:
                old_a, old_b = old_b, old_a

            # Clamp to candidates that passed condition
            tmp.append((max(old_a, l), min(old_b, r)))

            # Include candidates that skipped this operation.
            # It is possible that a > min(b, l -1) so we need to handle it later
            tmp.append((a, min(b, l - 1)))  # left
            tmp.append((max(a, r + 1), b))  # right

        # Merge ranges
        acc_ranges = []
        for l, r in sorted(tmp):
            if l > r:
                continue
            if acc_ranges and acc_ranges[-1][1] + 1 == l:
                acc_ranges[-1] = (acc_ranges[-1][0], r)
            else:
                acc_ranges.append((l, r))

    return sum(r - l + 1 for l, r in acc_ranges)


print(part1())
print(part2())
