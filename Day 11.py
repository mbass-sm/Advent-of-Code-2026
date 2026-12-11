import re

def run_logistics(program: str, acc: int = 2026) -> int:
    pattern = re.compile(
        r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
    )

    for line in program.strip().splitlines():
        line = line.strip()
        if not line:
            continue

        m = pattern.fullmatch(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line}")

        add_val, sub_val, op, cond_val = m.groups()

        if op is not None:
            y = int(cond_val)
            if (op == "<" and not (acc < y)) or (op == ">" and not (acc > y)):
                continue

        if add_val is not None:
            acc = acc + int(add_val)
        else:
            acc = int(sub_val) - acc

    return acc

def parse_instructions(program: str) -> list[tuple[str, int, str | None, int | None]]:
    pattern = re.compile(
        r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
    )
    instrs = []

    for line in program.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = pattern.fullmatch(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line}")

        add_val, sub_val, op, cond_val = m.groups()
        if add_val is not None:
            kind, x = "add", int(add_val)
        else:
            kind, x = "sub", int(sub_val)
        y = int(cond_val) if op is not None else None
        instrs.append((kind, x, op, y))

    return instrs

def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            merged[-1] = (prev_lo, max(prev_hi, hi))
        else:
            merged.append((lo, hi))
    return merged

def count_valid_locations(program: str, target: int = 2026) -> int:
    instrs = parse_instructions(program)
    intervals = [(target, target)]

    for kind, x, op, y in reversed(instrs):
        next_intervals = []

        for lo, hi in intervals:
            # Inverse of the operation if it executed
            if kind == "add":
                pre_lo, pre_hi = lo - x, hi - x
            else:  # acc = x - acc (reverses interval order)
                pre_lo, pre_hi = x - hi, x - lo

            if op is None:
                next_intervals.append((pre_lo, pre_hi))
            elif op == "<":
                # Executed: v_before < y  =>  v_before <= y - 1
                t_hi = min(pre_hi, y - 1)
                if pre_lo <= t_hi:
                    next_intervals.append((pre_lo, t_hi))
                # Skipped: v_before >= y  (value unchanged)
                f_lo = max(lo, y)
                if f_lo <= hi:
                    next_intervals.append((f_lo, hi))
            else:  # op == ">"
                # Executed: v_before > y  =>  v_before >= y + 1
                t_lo = max(pre_lo, y + 1)
                if t_lo <= pre_hi:
                    next_intervals.append((t_lo, pre_hi))
                # Skipped: v_before <= y  (value unchanged)
                f_hi = min(hi, y)
                if lo <= f_hi:
                    next_intervals.append((lo, f_hi))

        intervals = merge_intervals(next_intervals)

    return sum(hi - lo + 1 for lo, hi in intervals)

# Verify against the puzzle example
example = """
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""
assert run_logistics(example, 2026) == 3545

with open("Day 11.txt", "r") as file:
    puzzle_input = file.read()

print(run_logistics(puzzle_input, 2026))



# Verify against the puzzle example
example = """
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""
assert count_valid_locations(example, 2026) == 40


print(count_valid_locations(puzzle_input, 2026))