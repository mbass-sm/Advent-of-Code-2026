from collections import deque
import math
import heapq

def bfs_distances(grid: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    rows, cols = len(grid), len(grid[0])
    dist = {start: 0}
    queue = deque([start])

    while queue:
        r, c = queue.popleft()
        d = dist[(r, c)] + 1
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in dist:
                dist[(nr, nc)] = d
                queue.append((nr, nc))
    return dist

def hungarian(cost: list[list[int]]) -> int:
    """Minimum-weight bipartite matching for an n x m cost matrix (n <= m)."""
    n, m = len(cost), len(cost[0])
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [math.inf] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = math.inf
            j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    return -v[0]

def solve_region(grid: list[str]) -> int:
    robots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
    shelters = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"]

    INF = 10**9
    cost = []
    for rob in robots:
        dists = bfs_distances(grid, rob)
        cost.append([dists.get(sh, INF) for sh in shelters])

    return hungarian(cost)

def solve_all(puzzle_input: str) -> int:
    regions = [
        [line.strip() for line in block.strip().splitlines() if line.strip()]
        for block in puzzle_input.strip().split("\n\n")
        if block.strip()
    ]
    return math.prod(solve_region(region) for region in regions)

def solve_region_broadcast(grid: list[str]) -> int:
    rows, cols = len(grid), len(grid[0])
    robots = tuple(sorted((r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"))
    shelters = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"}

    # Precompute shortest distance from every open tile to the nearest shelter
    dist_to_shelter = {s: 0 for s in shelters}
    queue = deque(shelters)
    while queue:
        r, c = queue.popleft()
        d = dist_to_shelter[(r, c)] + 1
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in dist_to_shelter:
                dist_to_shelter[(nr, nc)] = d
                queue.append((nr, nc))

    # Process front-most robots first for each broadcast direction
    moves = [
        (-1, 0, lambda p: p[0]),    # Up: smallest row first
        (1, 0, lambda p: -p[0]),    # Down: largest row first
        (0, -1, lambda p: p[1]),    # Left: smallest col first
        (0, 1, lambda p: -p[1]),    # Right: largest col first
    ]

    def step(state: tuple[tuple[int, int], ...], dr: int, dc: int, key_fn) -> tuple[tuple[int, int], ...]:
        occupied = set(state)
        new_pos = []
        for r, c in sorted(state, key=key_fn):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in occupied:
                occupied.remove((r, c))
                occupied.add((nr, nc))
                new_pos.append((nr, nc))
            else:
                new_pos.append((r, c))
        new_pos.sort()
        return tuple(new_pos)

    # A* search: f = g + max(dist_to_shelter[p] for p in state)
    h0 = max(dist_to_shelter[p] for p in robots)
    pq = [(h0, 0, robots)]
    best_g = {robots: 0}

    while pq:
        _, g, state = heapq.heappop(pq)
        if g > best_g.get(state, math.inf):
            continue
        if all(p in shelters for p in state):
            return g

        ng = g + 1
        for dr, dc, key_fn in moves:
            nxt = step(state, dr, dc, key_fn)
            if ng < best_g.get(nxt, math.inf):
                best_g[nxt] = ng
                h = max(dist_to_shelter[p] for p in nxt)
                heapq.heappush(pq, (ng + h, ng, nxt))

    raise ValueError("No broadcast solution found for region.")

def solve_all_broadcast(puzzle_input: str) -> int:
    regions = [
        [line.strip() for line in block.strip().splitlines() if line.strip()]
        for block in puzzle_input.strip().split("\n\n")
        if block.strip()
    ]
    return math.prod(solve_region_broadcast(region) for region in regions)

# Verify against the puzzle examples
examples = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

assert solve_all(examples) == 48384

with open("Day 10.txt", "r") as file:
    puzzle_input = file.read()

print(solve_all(puzzle_input))

assert solve_all_broadcast(examples) == 11424

print(solve_all_broadcast(puzzle_input))