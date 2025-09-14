import random
import copy


def move_left(row, size=4):
    """
    Move and merge a single row to the left with special tile rules:
    - '0' tile: blocks movement and merging
    - '*2' tile: merges with the number in front of it, not with another '*2'
    - '1' tile: moves, but cannot merge with other '1'; can be turned into 2 by '*2' after it
    """
    # Helper to identify tile types
    def is_zero(x):
        return x == 0 or x == '0'
    def is_star2(x):
        return x == '*2'
    def is_one(x):
        return x == 1 or x == '1'
    def is_number(x):
        return isinstance(x, int) and x > 1
    def is_mergeable(a, b):
        # Standard merge
        if a is None or b is None:
            return False
        if is_zero(a) or is_zero(b):
            return False
        if is_star2(a) and is_star2(b):
            return False
        if is_one(a) and is_one(b):
            return False
        if is_star2(a):
            # '*2' merges with any number in front (not another '*2')
            if is_number(b) or is_one(b):
                return True
            return False
        if is_one(a):
            # '1' only merges if b is '*2'
            return is_star2(b)
        return a == b

    # Step 1: Compact row, keeping '0' tiles in place and treating them as blockers
    compacted = []
    i = 0
    while i < len(row):
        if row[i] is None:
            i += 1
            continue
        if is_zero(row[i]):
            compacted.append('0')
            i += 1
            continue
        compacted.append(row[i])
        i += 1

    # Step 2: Process merges with special rules
    result = []
    skip_next = False
    i = 0
    while i < len(compacted):
        if skip_next:
            skip_next = False
            i += 1
            continue
        # Blockers: '0' tile
        if is_zero(compacted[i]):
            result.append('0')
            i += 1
            continue
        # '*2' tile: merge with tile in front (if possible), but not with another '*2'
        if is_star2(compacted[i]):
            # If there is a tile in front (result[-1]), and it's not '*2' or '0', merge
            if len(result) > 0:
                prev = result[-1]
                if not is_zero(prev) and not is_star2(prev) and prev is not None:
                    # Merge: prev + prev (if number), or prev->2 if '1'
                    if is_one(prev):
                        result[-1] = 2
                    elif is_number(prev):
                        result[-1] = prev * 2
                    # After merge, keep '*2' tile
                    result.append('*2')
                    # After a merge, do NOT allow the next '*2' to merge with the result of this merge
                    skip_next = True
                    i += 1
                    continue
            # If cannot merge, just move '*2'
            result.append('*2')
            i += 1
            continue
        # '1' tile: cannot merge with another '1', but if next is '*2', merge
        if is_one(compacted[i]):
            # If next is '*2', merge '1' and '*2' to 2, keep '*2'
            if i+1 < len(compacted) and is_star2(compacted[i+1]):
                result.append(2)
                result.append('*2')
                skip_next = True
                i += 2
                continue
            # Otherwise, just move '1'
            result.append('1')
            i += 1
            continue
        # Standard number: merge with next if same and not blocked by '0' or '*2'
        if is_number(compacted[i]):
            if i+1 < len(compacted) and is_number(compacted[i+1]) and compacted[i] == compacted[i+1]:
                result.append(compacted[i]*2)
                i += 2
                continue
            else:
                result.append(compacted[i])
                i += 1
                continue
        # Fallback: just move tile
        result.append(compacted[i])
        i += 1
    # Pad with nulls to maintain row length
    while len(result) < size:
        result.append(None)
    return result[:size]



def move_right(row, size=4):
    """Move and merge a single row to the right with special tile rules"""
    reversed_row = row[::-1]
    moved = move_left(reversed_row, size)
    return moved[::-1]


def transpose(grid):
    """Transpose the grid"""
    size = len(grid)
    return [[grid[j][i] for j in range(size)] for i in range(size)]


def move_grid(grid, direction):
    """Move the entire grid in the specified direction"""
    size = len(grid)
    if direction == "LEFT":
        return [move_left(row, size) for row in grid]
    elif direction == "RIGHT":
        return [move_right(row, size) for row in grid]
    elif direction == "UP":
        transposed = transpose(grid)
        moved = [move_left(row, size) for row in transposed]
        return transpose(moved)
    elif direction == "DOWN":
        transposed = transpose(grid)
        moved = [move_right(row, size) for row in transposed]
        return transpose(moved)
    else:
        return grid


def grids_equal(grid1, grid2):
    """Check if two grids are identical"""
    size = len(grid1)
    for i in range(size):
        for j in range(size):
            if grid1[i][j] != grid2[i][j]:
                return False
    return True


def get_empty_cells(grid):
    """Get list of empty cell coordinates"""
    size = len(grid)
    empty = []
    for i in range(size):
        for j in range(size):
            if grid[i][j] is None:
                empty.append((i, j))
    return empty


def add_random_tile(grid):
    """Add a random tile (2 or 4) to an empty cell"""
    empty_cells = get_empty_cells(grid)
    if not empty_cells:
        return grid
    row, col = random.choice(empty_cells)
    # 90% chance of 2, 10% chance of 4
    value = 2 if random.random() < 0.9 else 4
    new_grid = copy.deepcopy(grid)
    new_grid[row][col] = value
    return new_grid


def check_win(grid):
    """Check if the player has won (reached 2048)"""
    for row in grid:
        for cell in row:
            if cell == 2048:
                return True
    return False


def can_move(grid):
    """Check if any moves are possible"""
    size = len(grid)
    if get_empty_cells(grid):
        return True
    # Check for possible merges horizontally
    for row in grid:
        for i in range(size-1):
            a, b = row[i], row[i+1]
            if a is None or b is None:
                continue
            # Use mergeable logic from move_left
            def is_zero(x):
                return x == 0 or x == '0'
            def is_star2(x):
                return x == '*2'
            def is_one(x):
                return x == 1 or x == '1'
            def is_number(x):
                return isinstance(x, int) and x > 1
            def is_mergeable(a, b):
                if a is None or b is None:
                    return False
                if is_zero(a) or is_zero(b):
                    return False
                if is_star2(a) and is_star2(b):
                    return False
                if is_one(a) and is_one(b):
                    return False
                if is_star2(a):
                    if is_number(b) or is_one(b):
                        return True
                    return False
                if is_one(a):
                    return is_star2(b)
                return a == b
            if is_mergeable(a, b):
                return True
    # Check for possible merges vertically
    for i in range(size-1):
        for j in range(size):
            a, b = grid[i][j], grid[i+1][j]
            if a is None or b is None:
                continue
            # Use same mergeable logic
            def is_zero(x):
                return x == 0 or x == '0'
            def is_star2(x):
                return x == '*2'
            def is_one(x):
                return x == 1 or x == '1'
            def is_number(x):
                return isinstance(x, int) and x > 1
            def is_mergeable(a, b):
                if a is None or b is None:
                    return False
                if is_zero(a) or is_zero(b):
                    return False
                if is_star2(a) and is_star2(b):
                    return False
                if is_one(a) and is_one(b):
                    return False
                if is_star2(a):
                    if is_number(b) or is_one(b):
                        return True
                    return False
                if is_one(a):
                    return is_star2(b)
                return a == b
            if is_mergeable(a, b):
                return True
    return False


def process_2048_move(grid, merge_direction):
    """
    Process a 2048 move and return the result
    Args:
        grid: NxN grid with numbers, '0', '*2', '1', and nulls
        merge_direction: "UP", "DOWN", "LEFT", or "RIGHT"
    Returns:
        dict with 'nextGrid' and 'endGame' keys
    """
    new_grid = move_grid(grid, merge_direction)
    if grids_equal(grid, new_grid):
        next_grid = new_grid
    else:
        next_grid = add_random_tile(new_grid)
    end_game = None
    if check_win(next_grid):
        end_game = "win"
    elif not can_move(next_grid):
        end_game = "lose"
    return {
        "nextGrid": next_grid,
        "endGame": end_game
    }

# Test the implementation

if __name__ == "__main__":
    # Example: 6x6 grid with special tiles
    test_grid = [
        [None, 2, None, 2],
        [None, None, None, None],
        [None, '*2', 2, None],
        [None, None, None, None],
    ]
    print("Initial grid:")
    for row in test_grid:
        print(row)
    # Test moving left
    result = process_2048_move(test_grid, "LEFT")
    print("\nAfter moving LEFT:")
    for row in result["nextGrid"]:
        print(row)
    print(f"End game: {result['endGame']}")