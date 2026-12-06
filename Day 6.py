from collections import defaultdict, deque
from collections import defaultdict

def find_center_light(puzzle_input: str) -> str:
    graph = defaultdict(set)

    # 1. Build the undirected adjacency list
    for line in puzzle_input.strip().splitlines():
        if not line.strip():
            continue
        node, neighbors = line.strip().split("-")
        for nb in neighbors.split(","):
            graph[node].add(nb)
            graph[nb].add(node)

    # 2. Start BFS from all boundary nodes (degree < 4)
    visited = {node for node, nbs in graph.items() if len(nbs) < 4}
    queue = deque(visited)
    last_light = None

    # 3. Peel inward layer by layer; the last node popped is the center
    while queue:
        last_light = queue.popleft()
        for nb in graph[last_light]:
            if nb not in visited:
                visited.add(nb)
                queue.append(nb)

    return last_light

SYMMETRIES = [
    lambda r, c: (r, c),
    lambda r, c: (r, -c),
    lambda r, c: (-r, c),
    lambda r, c: (-r, -c),
    lambda r, c: (c, r),
    lambda r, c: (c, -r),
    lambda r, c: (-c, r),
    lambda r, c: (-c, -r),
]

def build_grid_coords(puzzle_input: str) -> dict[str, tuple[int, int]]:
    graph = defaultdict(set)
    for line in puzzle_input.strip().splitlines():
        if not line.strip():
            continue
        node, neighbors = line.strip().split("-")
        for nb in neighbors.split(","):
            graph[node].add(nb)
            graph[nb].add(node)

    # 1. Start at any corner (degree 2) and pick one neighbor to start Row 0
    corner = next(node for node, nbs in graph.items() if len(nbs) == 2)
    row0 = [corner, next(iter(graph[corner]))]
    placed = set(row0)

    # 2. Walk along the top edge (degree <= 3) until reaching the next corner
    while len(graph[row0[-1]]) != 2:
        nxt = next(
            nb for nb in graph[row0[-1]]
            if nb not in placed and len(graph[nb]) <= 3
        )
        row0.append(nxt)
        placed.add(nxt)

    n = len(row0)
    grid = [row0]

    # 3. Fill remaining rows using left and top neighbors
    for r in range(1, n):
        first = next(nb for nb in graph[grid[r - 1][0]] if nb not in placed)
        row = [first]
        placed.add(first)
        for c in range(1, n):
            common = (graph[grid[r - 1][c]] & graph[row[c - 1]]) - placed
            nxt = next(iter(common))
            row.append(nxt)
            placed.add(nxt)
        grid.append(row)

    return {
        light_id: (r, c)
        for r, row in enumerate(grid)
        for c, light_id in enumerate(row)
    }

def find_light_coords(
    puzzle_input: str,
    anchors: dict[str, tuple[int, int]],
    target_id: str,
) -> tuple[int, int]:
    coords = build_grid_coords(puzzle_input)
    anchor_items = list(anchors.items())
    first_id, (tx0, ty0) = anchor_items[0]

    for sym in SYMMETRIES:
        u0, v0 = sym(*coords[first_id])
        dx, dy = tx0 - u0, ty0 - v0

        # Check if this rotation/flip + translation aligns all anchor lights
        if all(
            (sym(*coords[lid])[0] + dx, sym(*coords[lid])[1] + dy) == target_pos
            for lid, target_pos in anchor_items[1:]
        ):
            ut, vt = sym(*coords[target_id])
            return (ut + dx, vt + dy)

    raise ValueError("No valid orientation found for the given anchors.")

with open("Day 6.txt", "r") as file:
    puzzle_input = file.read()

print(find_center_light(puzzle_input))

actual_anchors = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
x, y = find_light_coords(puzzle_input, actual_anchors, "2026")
print(f"{x},{y}")