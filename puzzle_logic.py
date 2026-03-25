# ============================================================
#   15-PUZZLE SOLVER — ITERATIVE DEEPENING DEPTH-FIRST SEARCH
#   NAME: Okechukwu Wisdom Chidera
#   REG NO: 2023/257039
#   DEPT: Computer Science
#   COURSE CODE: COS335
# ============================================================


# ─────────────────────────────────────────────
#  1. PRINT THE BOARD
# ─────────────────────────────────────────────
def print_board(state):
    """Display the 4x4 puzzle grid in a readable format."""
    print("+----+----+----+----+")
    for i in range(4):
        row = state[i * 4 : i * 4 + 4]
        print("| " + " | ".join(f"{n:2}" if n != 0 else "  " for n in row) + " |")
        print("+----+----+----+----+")


# ─────────────────────────────────────────────
#  2. CHECK SOLVABILITY
# ─────────────────────────────────────────────
def is_solvable(state):
    """
    A 4x4 15-puzzle is solvable if and only if:
        (number of inversions) + (blank tile's row from the bottom, 1-indexed)
    is an EVEN number.

    An inversion is any pair (i, j) where i < j but tile[i] > tile[j].
    The blank tile (0) is excluded from inversion counting.
    blank_row_from_bottom is 0-indexed (bottom row = 0, top row = 3).
    """
    tiles = [t for t in state if t != 0]
    inversions = sum(
        1 for i in range(len(tiles))
          for j in range(i + 1, len(tiles))
          if tiles[i] > tiles[j]
    )
    blank_row = state.index(0) // 4            # 0-indexed row from top
    blank_row_from_bottom = 3 - blank_row      # 0-indexed row from bottom
    return (inversions + blank_row_from_bottom) % 2 == 0


# ─────────────────────────────────────────────
#  3. GENERATE SUCCESSOR STATES (VALID MOVES)
# ─────────────────────────────────────────────
def get_successors(state):
    """
    Find the blank tile (0), then generate all valid neighbouring
    states by sliding a tile UP, DOWN, LEFT, or RIGHT into the blank.

    NOTE: 'UP' means the blank moves up (a tile from above slides down).

    Returns a list of (new_state_tuple, move_name) pairs.
    """
    successors = []
    idx = state.index(0)
    row, col = divmod(idx, 4)

    possible_moves = {
        'UP':    (row - 1, col),
        'DOWN':  (row + 1, col),
        'LEFT':  (row, col - 1),
        'RIGHT': (row, col + 1),
    }

    for move_name, (r, c) in possible_moves.items():
        if 0 <= r < 4 and 0 <= c < 4:              # stay within the 4x4 grid
            new_idx = r * 4 + c
            new_state = list(state)
            new_state[idx], new_state[new_idx] = new_state[new_idx], new_state[idx]
            successors.append((tuple(new_state), move_name))

    return successors


# ─────────────────────────────────────────────
#  4. DEPTH-LIMITED SEARCH (DLS)
# ─────────────────────────────────────────────
def dls(state, goal, limit, path, visited):
    """
    Recursive Depth-Limited Search — the core engine of IDDFS.

    Parameters:
        state   : current board state (tuple of 16 ints)
        goal    : target board state  (tuple of 16 ints)
        limit   : remaining depth budget
        path    : list of moves taken so far
        visited : set of states on the current path (for cycle detection)

    Returns:
        list of moves  -> solution path found
        "cutoff"       -> depth limit was reached before a solution
        None           -> dead end; no solution exists on this branch
    """
    if state == goal:
        return path                         # goal reached — return solution

    if limit == 0:
        return "cutoff"                     # depth budget exhausted

    cutoff_occurred = False
    visited.add(state)                      # mark state on the current path

    for successor, move in get_successors(state):
        if successor not in visited:        # skip cycles
            result = dls(successor, goal, limit - 1, path + [move], visited)

            if result == "cutoff":
                cutoff_occurred = True      # record that cutoff happened
            elif result is not None:
                return result               # solution found — bubble it up

    visited.remove(state)                   # backtrack: unmark so siblings can visit
    return "cutoff" if cutoff_occurred else None


# ─────────────────────────────────────────────
#  5. ITERATIVE DEEPENING DFS  (IDDFS)
# ─────────────────────────────────────────────
def iddfs(start, goal, max_depth=50):
    """
    Outer IDDFS loop.

    Runs DLS with depth limits 0, 1, 2, ... up to max_depth.
    Each iteration starts fresh from the root — this is what makes
    IDDFS complete and optimal (finds shortest path) while using
    only O(depth) memory like DFS.

    Returns:
        (solution_path, depth_found)  on success
        (None, -1)                    if no solution exists within max_depth
    """
    for depth in range(max_depth + 1):
        print(f"  Trying depth limit {depth:>3} ...", end="  ")
        visited = set()
        result = dls(start, goal, depth, [], visited)

        if result == "cutoff":
            print("cutoff — going deeper")
            continue
        elif result is None:
            print("no solution on this branch")
            return None, -1
        else:
            print("SOLUTION FOUND")
            return result, depth

    print(f"\nReached max depth ({max_depth}) without a solution.")
    return None, -1


# ─────────────────────────────────────────────
#  6. REPLAY THE SOLUTION STEP-BY-STEP
# ─────────────────────────────────────────────
def replay_solution(start, moves):
    """
    Re-apply each move and print the board after every step,
    so you can visually verify the solution path.
    """
    state = start
    print("\n-- Initial State --")
    print_board(state)

    delta = {
        'UP':    (-1,  0),
        'DOWN':  ( 1,  0),
        'LEFT':  ( 0, -1),
        'RIGHT': ( 0,  1),
    }

    for step, move in enumerate(moves, 1):
        idx = state.index(0)
        row, col = divmod(idx, 4)
        dr, dc = delta[move]
        new_idx = (row + dr) * 4 + (col + dc)
        new_state = list(state)
        new_state[idx], new_state[new_idx] = new_state[new_idx], new_state[idx]
        state = tuple(new_state)
        print(f"\n-- Step {step}: Blank moves {move} --")
        print_board(state)


# ─────────────────────────────────────────────
#  7. MAIN — RUN THE SOLVER
# ─────────────────────────────────────────────
if __name__ == "__main__":

    # ── Goal state ───────────────────────────────────────────────────
    # Tiles 1-15 in order, blank tile (0) at the bottom-right corner.
    GOAL = (
         1,  2,  3,  4,
         5,  6,  7,  8,
         9, 10, 11, 12,
        13, 14, 15,  0
    )

    # ── Start state ──────────────────────────────────────────────────
    # This configuration is exactly 7 moves away from the goal.
    # It was generated by working backwards from GOAL:
    #   UP -> LEFT -> UP -> LEFT -> DOWN -> RIGHT -> DOWN
    # Change this to test different puzzles (ensure is_solvable passes).
    START = (
         1,  2,  3,  4,
         5, 10,  6,  8,
         9,  7, 15, 11,
        13, 14,  0, 12
    )
    # NOTE: The above START was generated by applying these moves to GOAL:
    #   UP -> LEFT -> UP -> LEFT -> DOWN -> RIGHT -> DOWN
    # Solution is therefore the reverse: UP -> LEFT -> UP -> RIGHT -> DOWN -> RIGHT -> DOWN

    # ── Banner ───────────────────────────────────────────────────────
    print("=" * 48)
    print("    15-PUZZLE SOLVER — IDDFS ALGORITHM")
    print("=" * 48)

    print("\n  Start State:")
    print_board(START)

    print("\n  Goal State:")
    print_board(GOAL)

    # ── Solvability check ────────────────────────────────────────────
    print("\n  Checking solvability ...")
    if not is_solvable(START):
        print("  This configuration is UNSOLVABLE. Exiting.\n")
        exit()
    print("  Puzzle is solvable!\n")

    # ── Run IDDFS ────────────────────────────────────────────────────
    print("  IDDFS Search Progress:")
    print("  " + "-" * 40)
    solution, depth_found = iddfs(START, GOAL, max_depth=50)

    # ── Results ──────────────────────────────────────────────────────
    print("\n" + "=" * 48)
    if solution:
        print(f"  SOLUTION FOUND at depth  : {depth_found}")
        print(f"  Total moves required     : {len(solution)}")
        print(f"  Move sequence:")
        print(f"    {' -> '.join(solution)}")
        print("=" * 48)

        show = input("\n  Show step-by-step replay? (y/n): ").strip().lower()
        if show == 'y':
            replay_solution(START, solution)
            print("\n  -- Goal Reached --")
    else:
        print("  No solution found within the depth limit.")
        print("=" * 48)