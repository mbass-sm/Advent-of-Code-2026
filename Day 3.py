def count_tree_squares(grid: list[str]) -> int:
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    total_squares = 0

    for r in range(rows):
        # Collect column indices of all trees in the current row
        tree_cols = [c for c in range(cols) if grid[r][c] == '#']
        
        for i in range(len(tree_cols)):
            c1 = tree_cols[i]
            for j in range(i + 1, len(tree_cols)):
                c2 = tree_cols[j]
                bottom_r = r + (c2 - c1)
                
                # Stop checking wider squares once bottom_r goes past the grid
                if bottom_r >= rows:
                    break
                    
                if grid[bottom_r][c1] == '#' and grid[bottom_r][c2] == '#':
                    total_squares += 1

    return total_squares

with open("Day 3.txt", "r") as file:
    grid = [line.strip() for line in file if line.strip()]

print(count_tree_squares(grid))




def count_all_tree_squares(grid: list[str]) -> int:
    # Store all tree coordinates in a list (row-major order) and a set for O(1) lookup
    trees = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == '#'
    ]
    tree_set = set(trees)
    total_squares = 0

    for i, (r1, c1) in enumerate(trees):
        for r2, c2 in trees[i + 1:]:
            dr = r2 - r1
            dc = c2 - c1

            # Enforce a unique "top-most, then right-going" edge per square
            if dc <= 0:
                continue

            # Rotate (dr, dc) by 90 degrees clockwise to find the other two corners
            p3 = (r2 + dc, c2 - dr)
            p4 = (r1 + dc, c1 - dr)

            if p3 in tree_set and p4 in tree_set:
                total_squares += 1

    return total_squares

print(count_all_tree_squares(grid))