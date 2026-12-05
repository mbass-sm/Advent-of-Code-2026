import re

def apply_button(val: int, btn: str) -> int:
    if btn == "oct":
        return int(oct(val)[2:])
    if btn == "bksp":
        return val // 10
    if btn.startswith("*"):
        return val * int(btn[1:])
    if btn.startswith("/"):
        return val // int(btn[1:])
    if "->" in btn:
        a, b = btn.split("->")
        return int(str(val).replace(a, b))
    return int(str(val) + btn)

def sum_reachable(puzzle_input: str, max_presses: int = 3) -> int:
    buttons = re.findall(r"\[([^\]]+)\]", puzzle_input)

    reachable = {0}
    frontier = {0}

    for _ in range(max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                new_val = apply_button(val, btn)
                if new_val not in reachable:
                    reachable.add(new_val)
                    next_frontier.add(new_val)
        frontier = next_frontier

    return sum(reachable)

def sum_all_reachable(puzzle_input: str, max_val: int = 9999) -> int:
    buttons = re.findall(r"\[([^\]]+)\]", puzzle_input)

    reachable = {0}
    frontier = {0}

    while frontier:
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                new_val = apply_button(val, btn)
                if new_val <= max_val and new_val not in reachable:
                    reachable.add(new_val)
                    next_frontier.add(new_val)
        frontier = next_frontier

    return sum(reachable)

example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
assert sum_reachable(example, max_presses=3) == 4268
assert sum_all_reachable(example) == 35332647

with open("Day 5.txt", "r") as file:
    puzzle_input = file.read()

print(sum_reachable(puzzle_input, max_presses=3))
print(sum_all_reachable(puzzle_input))