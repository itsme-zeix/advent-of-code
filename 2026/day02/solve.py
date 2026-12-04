from collections import Counter

COLOURS = "roygbv"
DOUBLE_COLOURS = COLOURS * 2

with open("input.txt", "r") as f:
    instructions = f.read().strip()

lut = {}  # state transitions
for i, ch in enumerate(COLOURS):
    lut[ch] = {}
    for j in range(i + 1, len(DOUBLE_COLOURS)):
        other_ch = DOUBLE_COLOURS[j]
        lut[ch][other_ch] = j - i
        if ch == other_ch:
            break

# Part 1
curr = "r"
res = 0
for op in instructions:
    res += lut[curr][op]
    curr = op

print(f"Part 1: {res}")

# Part 2
# Best distance is achieved by repeating the same color,
# then optimally moving between colours
count = Counter(instructions)

res = 0
prev = "r"
for ch in "rvbgyo":  # sorted roygbv in reverse, then start with r
    res += (count[ch] - 1) * 6 + lut[prev][ch]
    prev = ch

print(f"Part 2: {res}")
