from math import isqrt


def read_and_parse(file_name):
    with open(file_name, "r") as f:
        lines = f.readlines()
    seed = lines[0].split()[-1]
    start = int(lines[1].split()[-1])
    length = int(lines[2].split()[-1])
    return seed, start, length


def part1():
    # Build it instead of doing math lol
    seed, start, length = read_and_parse("input.txt")
    seed = list(seed)
    i = 0
    while len(seed) < start + length - 1:
        new = seed[i : i + i + 1][::-1]
        seed.extend(new)
        i += 1
    return "".join(seed[start - 1 : start + length - 1])  # 1-indexed


"""
Using given example.
1. Char at index 5 comes from 0
2. Char at index 6,7 comes from 2,1
3. Char at index 8,9,10 comes from 4,3,2
4. Char at index 11,12,13,14 comes from 6,5,4,3

- Starting char = len(seed) + n(n+1)/2 where n is the 0-indexed number of rounds
- The chars from that step come from chars ending at = len(seed) + n(n+1)/2
^ we can recursively repeat this to find out the relevant ones we need to generate and check
"""


def triangular(n):
    return n * (n + 1) // 2


def part2():
    seed, start, length = read_and_parse("input.txt")
    start += 100000000000000
    res = []
    for i in range(start - 1, start - 1 + length):  # 0 indexed
        while i >= len(seed):
            # Figure out start of that added part that contains i:
            # - largest n where 1 + 2 + ... + n = triangular(n) <= i - len(seed)
            # - Solve its quadratic eqn: n = (-b + isqrt(b^2 - 4ac)) // 2a
            # - The `//` will help floor for us to get largest n automatically
            a = 1
            b = 1
            c = -2 * (i - len(seed))
            discriminant = b**2 - 4 * a * c
            n = (-b + isqrt(discriminant)) // (2 * a)  # alr floors n for us

            # Calculate and include offset of i from the starting char of that part
            offset = i - (len(seed) + triangular(n))
            i = 2 * n - offset

        res.append(seed[i])

    return "".join(res)


print(part1())
print(part2())
