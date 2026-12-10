DIRS = {
    "U": (-1, 0, "D"),
    "D": (1, 0, "U"),
    "L": (0, -1, "R"),
    "R": (0, 1, "L"),
}

TILE_TO_DIRS = {
    "|": frozenset({"U", "D"}),
    "-": frozenset({"L", "R"}),
    "F": frozenset({"D", "R"}),
    "7": frozenset({"D", "L"}),
    "L": frozenset({"U", "R"}),
    "J": frozenset({"U", "L"}),
}
DIRS_TO_TILE = {dirs: tile for tile, dirs in TILE_TO_DIRS.items()}

PRINT_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

def solve_mainboard(puzzle_input: str) -> int:
    grid = [list(line.strip()) for line in puzzle_input.strip().splitlines() if line.strip()]
    rows, cols = len(grid), len(grid[0])

    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != ".":
                    continue

                must = set()
                cant = set()

                for d, (dr, dc, opp) in DIRS.items():
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols):
                        cant.add(d)
                    else:
                        nb = grid[nr][nc]
                        if nb == "#":
                            cant.add(d)
                        elif nb in TILE_TO_DIRS:
                            if opp in TILE_TO_DIRS[nb]:
                                must.add(d)
                            else:
                                cant.add(d)

                if len(must) == 2:
                    grid[r][c] = DIRS_TO_TILE[frozenset(must)]
                    changed = True
                elif len(cant) == 2:
                    remaining = frozenset(DIRS.keys()) - cant
                    grid[r][c] = DIRS_TO_TILE[remaining]
                    changed = True

    total_time = 0
    for r in range(rows):
        for c in range(cols):
            tile = grid[r][c]
            if tile in PRINT_TIME:
                position_factor = 1 + r + 1000 * c
                total_time += PRINT_TIME[tile] * position_factor

    return total_time

def solve_single_loop(puzzle_input: str) -> int:
    grid = [list(line.strip()) for line in puzzle_input.strip().splitlines() if line.strip()]
    rows, cols = len(grid), len(grid[0])
    total_traces = sum(ch != "#" for row in grid for ch in row)

    def build_components(g):
        parent = {(r, c): (r, c) for r in range(rows) for c in range(cols) if g[r][c] != "#"}
        size = {cell: 1 for cell in parent}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra == rb:
                return False, size[ra]  # Closes a loop of size size[ra]
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
            return True, size[ra]

        for r in range(rows):
            for c in range(cols):
                ch = g[r][c]
                if ch not in TILE_TO_DIRS:
                    continue
                for d in TILE_TO_DIRS[ch]:
                    dr, dc, opp = DIRS[d]
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols) or g[nr][nc] == "#":
                        return None
                    nb = g[nr][nc]
                    if nb in TILE_TO_DIRS:
                        if opp not in TILE_TO_DIRS[nb]:
                            return None  # Mismatched neighbor
                        if d in ("R", "D"):  # Add each confirmed tile-tile edge once
                            ok, comp_sz = union((r, c), (nr, nc))
                            if not ok and comp_sz < total_traces:
                                return None  # Premature loop
                    else:
                        # Confirmed edge from a known tile into a '.' cell
                        ok, comp_sz = union((r, c), (nr, nc))
                        if not ok and comp_sz < total_traces:
                            return None

        return size, find

    def propagate(g):
        g = [row[:] for row in g]
        while True:
            comp = build_components(g)
            if comp is None:
                return None
            size, find = comp

            changed = False
            for r in range(rows):
                for c in range(cols):
                    if g[r][c] != ".":
                        continue

                    must, cant = set(), set()
                    for d, (dr, dc, opp) in DIRS.items():
                        nr, nc = r + dr, c + dc
                        if not (0 <= nr < rows and 0 <= nc < cols) or g[nr][nc] == "#":
                            cant.add(d)
                        else:
                            nb = g[nr][nc]
                            if nb in TILE_TO_DIRS:
                                (must if opp in TILE_TO_DIRS[nb] else cant).add(d)

                    if len(must) > 2 or len(cant) > 2:
                        return None

                    # Keep only tile shapes that fit must/cant AND don't close a premature loop
                    valid_tiles = []
                    for tile, tdirs in TILE_TO_DIRS.items():
                        if not must.issubset(tdirs) or (tdirs & cant):
                            continue
                        roots = [find((r, c))]
                        closes_early = False
                        for d in tdirs - must:
                            dr, dc, _ = DIRS[d]
                            rn = find((r + dr, c + dc))
                            if rn in roots:
                                merged_sz = sum(size[rt] for rt in set(roots))
                                if merged_sz < total_traces:
                                    closes_early = True
                                    break
                            roots.append(rn)
                        if not closes_early:
                            valid_tiles.append(tile)

                    if not valid_tiles:
                        return None
                    if len(valid_tiles) == 1:
                        g[r][c] = valid_tiles[0]
                        changed = True

            if not changed:
                return g

    def backtrack(g):
        g = propagate(g)
        if g is None:
            return None

        # Pick the '.' cell with the fewest valid options (MRV heuristic)
        best_cell, best_tiles = None, None
        for r in range(rows):
            for c in range(cols):
                if g[r][c] != ".":
                    continue
                must, cant = set(), set()
                for d, (dr, dc, opp) in DIRS.items():
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols) or g[nr][nc] == "#":
                        cant.add(d)
                    else:
                        nb = g[nr][nc]
                        if nb in TILE_TO_DIRS:
                            (must if opp in TILE_TO_DIRS[nb] else cant).add(d)

                valid = [t for t, td in TILE_TO_DIRS.items() if must.issubset(td) and not (td & cant)]
                if best_tiles is None or len(valid) < len(best_tiles):
                    best_cell, best_tiles = (r, c), valid
                    if len(best_tiles) == 2:
                        break
            if best_tiles is not None and len(best_tiles) == 2:
                break

        if best_cell is None:
            return g  # All '.' cells filled and validated as a single closed loop

        r, c = best_cell
        for tile in best_tiles:
            g[r][c] = tile
            res = backtrack(g)
            if res is not None:
                return res
            g[r][c] = "."
        return None

    solved = backtrack(grid)
    if solved is None:
        raise ValueError("No single-loop solution found.")

    return sum(
        PRINT_TIME[solved[r][c]] * (1 + r + 1000 * c)
        for r in range(rows)
        for c in range(cols)
        if solved[r][c] in PRINT_TIME
    )

# Verify against all three puzzle examples
ex_small = """
...#..
......
F...F.
L..7..
......
...#..
"""
ex_tiny = """
F-7
|#|
L-J
"""
ex_large = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

assert solve_mainboard(ex_small) == 290521
assert solve_mainboard(ex_tiny) == 50104
assert solve_mainboard(ex_large) == 1853455

with open("Day 9.txt", "r") as file:
    puzzle_input = file.read()

print(solve_mainboard(puzzle_input))


# Verify against both Part 2 examples
ex1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
ex2 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

assert solve_single_loop(ex1) == 662985
assert solve_single_loop(ex2) == 2663193

print(solve_single_loop(puzzle_input))