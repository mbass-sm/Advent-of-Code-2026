import re
import sys
from collections import Counter
from fractions import Fraction

sys.setrecursionlimit(20000)

def find_location(puzzle_input: str, target: str = "SHOVEL") -> tuple[int, int]:
    rules = {}

    # 1. Parse all instructions into a lookup table
    for line in puzzle_input.strip().splitlines():
        line = line.strip()
        if not line:
            continue

        if m := re.fullmatch(r"([A-Z]+) is at ([+-]?\d+),([+-]?\d+)", line):
            name, x, y = m.groups()
            rules[name] = ("at", int(x), int(y))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            name, dx, dy, ref = m.groups()
            rules[name] = ("from", int(dx), int(dy), ref)
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            name, a, b = m.groups()
            rules[name] = ("between", a, b)

    # 2. Resolve coordinates on demand with memoization
    memo = {}

    def resolve(name: str) -> tuple[int, int]:
        if name in memo:
            return memo[name]

        rule = rules[name]
        kind = rule[0]

        if kind == "at":
            res = (rule[1], rule[2])
        elif kind == "from":
            x, y = resolve(rule[3])
            res = (x + rule[1], y + rule[2])
        else:  # "between"
            x1, y1 = resolve(rule[1])
            x2, y2 = resolve(rule[2])
            res = ((x1 + x2) // 2, (y1 + y2) // 2)

        memo[name] = res
        return res

    return resolve(target)

def resolve_all(puzzle_input: str) -> dict[str, tuple[int, int]]:
    rules = {}
    for line in puzzle_input.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"([A-Z]+) is at ([+-]?\d+),([+-]?\d+)", line):
            name, x, y = m.groups()
            rules[name] = ("at", int(x), int(y))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            name, dx, dy, ref = m.groups()
            rules[name] = ("from", int(dx), int(dy), ref)
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            name, a, b = m.groups()
            rules[name] = ("between", a, b)

    memo = {}
    visiting = set()

    def resolve(name: str) -> tuple[int, int] | None:
        if name in memo:
            return memo[name]
        if name not in rules or name in visiting:
            return None

        visiting.add(name)
        rule = rules[name]
        kind = rule[0]

        if kind == "at":
            res = (rule[1], rule[2])
        elif kind == "from":
            base = resolve(rule[3])
            res = (base[0] + rule[1], base[1] + rule[2]) if base else None
        else:  # "between"
            p1, p2 = resolve(rule[1]), resolve(rule[2])
            res = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2) if p1 and p2 else None

        visiting.remove(name)
        memo[name] = res
        return res

    for name in rules:
        resolve(name)

    print("PG is:")
    print(resolve("PG"))  # Debugging: Check if 'X' can be resolved

    return {k: v for k, v in memo.items() if v is not None}

def find_x_center(coords: dict[str, tuple[int, int]]) -> tuple[int, int]:
    pts = list(coords.values())

    # 1. Most common 45-degree diagonals: x - y = d1 and x + y = d2
    (d1, count1) = Counter(x - y for x, y in pts).most_common(1)[0]
    (d2, count2) = Counter(x + y for x, y in pts).most_common(1)[0]

    # Solve x - y = d1 and x + y = d2
    cx = (d1 + d2) // 2
    cy = (d2 - d1) // 2

    print(f"Resolved {len(pts)} points.")
    print(f"Diagonal 1 (x - y = {d1}): {count1} points")
    print(f"Diagonal 2 (x + y = {d2}): {count2} points")
    return (cx, cy)

with open("Day 7.txt", "r") as file:
    puzzle_input = file.read()

x, y = find_location(puzzle_input, "SHOVEL")
print(f"{x},{y}")


#Part 2

def solve_for_target(puzzle_input: str, target: str = "X") -> tuple[int, int]:
    # Each pivot maps: var -> (coeffs_dict, rhs_x, rhs_y)
    # representing sum(c * v for v, c in coeffs_dict.items()) == (rhs_x, rhs_y)
    pivots: dict[str, tuple[dict[str, Fraction], Fraction, Fraction]] = {}

    def add_equation(coeffs: dict[str, Fraction], rx: Fraction, ry: Fraction):
        # 1. Eliminate any variables that already have pivots
        for v in list(coeffs.keys()):
            if v in pivots:
                factor = coeffs.pop(v)
                p_coeffs, p_rx, p_ry = pivots[v]
                for pv, pc in p_coeffs.items():
                    if pv == v:
                        continue
                    new_val = coeffs.get(pv, Fraction(0)) - factor * pc
                    if new_val == 0:
                        coeffs.pop(pv, None)
                    else:
                        coeffs[pv] = new_val
                rx -= factor * p_rx
                ry -= factor * p_ry

        if not coeffs:
            return

        # 2. Normalize on a new pivot variable
        pivot_var = next(iter(coeffs))
        scale = coeffs[pivot_var]
        coeffs = {k: v / scale for k, v in coeffs.items()}
        rx /= scale
        ry /= scale

        # 3. Back-substitute this new pivot into all existing pivots
        for existing_var, (e_coeffs, e_rx, e_ry) in list(pivots.items()):
            if pivot_var in e_coeffs:
                factor = e_coeffs.pop(pivot_var)
                for pv, pc in coeffs.items():
                    if pv == pivot_var:
                        continue
                    new_val = e_coeffs.get(pv, Fraction(0)) - factor * pc
                    if new_val == 0:
                        e_coeffs.pop(pv, None)
                    else:
                        e_coeffs[pv] = new_val
                pivots[existing_var] = (e_coeffs, e_rx - factor * rx, e_ry - factor * ry)

        pivots[pivot_var] = (coeffs, rx, ry)

    # Parse all lines into linear equations
    for line in puzzle_input.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"([A-Z]+) is at ([+-]?\d+),([+-]?\d+)", line):
            name, x, y = m.groups()
            add_equation({name: Fraction(1)}, Fraction(int(x)), Fraction(int(y)))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            y, dx, dy, x = m.groups()
            add_equation({y: Fraction(1), x: Fraction(-1)}, Fraction(int(dx)), Fraction(int(dy)))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            z, a, b = m.groups()
            add_equation({z: Fraction(2), a: Fraction(-1), b: Fraction(-1)}, Fraction(0), Fraction(0))

    if target in pivots and len(pivots[target][0]) == 1:
        _, x, y = pivots[target]
        return int(x), int(y)

    raise ValueError(f"Could not uniquely determine coordinates for {target}")

x, y = solve_for_target(puzzle_input, "X")
print(f"{x},{y}")