
from collections import Counter

COLOR_INDEX = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}

def calculate_distance(program: str) -> int:
    pos = 0          # Starts at 'r' (index 0)
    total_steps = 0

    for color in program.strip():
        target = COLOR_INDEX[color]
        # Maps 0 -> 6, 1 -> 1, ..., 5 -> 5 in one expression
        distance = (target - pos - 1) % 6 + 1
        total_steps += distance
        pos = target

    return total_steps

# Verify against the puzzle examples
assert calculate_distance("obbvb") == 16
assert calculate_distance("roygbv") == 11
assert calculate_distance("vbgyor") == 30
assert calculate_distance("vvvvvv") == 35

# Run on your puzzle input
with open("Day 2.txt", "r") as file:
    program = file.read().strip()

print(calculate_distance(program))




COLORS = ['r', 'o', 'y', 'g', 'b', 'v']

def max_rearranged_distance(program: str) -> int:
    counts = Counter(program.strip())
    pos = 0          # Starts at 'r' (index 0)
    total_steps = 0

    while any(counts.values()):
        # Check distances from furthest (6) down to closest (1)
        for dist in range(6, 0, -1):
            target = (pos + dist) % 6
            color = COLORS[target]
            if counts[color] > 0:
                # First copy travels `dist`; all remaining copies travel 6 each
                total_steps += dist + (counts[color] - 1) * 6
                counts[color] = 0
                pos = target
                break

    return total_steps

# Verify against the puzzle examples
assert max_rearranged_distance("rybryb") == 32
assert max_rearranged_distance("vrvbvg") == 33
assert max_rearranged_distance("groovyyoyo") == 55
assert max_rearranged_distance("roygbvroygbvroygbv") == 103

# Run on your puzzle input
with open("Day 2.txt", "r") as file:
    program = file.read().strip()

print(max_rearranged_distance(program))