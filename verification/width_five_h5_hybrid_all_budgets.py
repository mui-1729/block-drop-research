"""Hybrid all-budget strategy certificate for 5x5 non-impartial play.

Run from the repository root:
    python verification/width_five_h5_hybrid_all_budgets.py

High-budget phase:
- Left uses the height-only rule from width_five_h5_strategy_reduction.py.
- The reachable high-board graph is closed under Left's rule and every Right reply.
- When the remaining clear budget falls below 6, the position belongs to a finite
  boundary set.

Low-budget phase:
- A finite state-based Left response policy covers all initial r=1..9 seeds and
  every boundary position.
- The final closure check does not use positive-budget minimax values; it checks
  all Right replies, the specified Left responses, and no-clear terminal leaves.

This is a computer-assisted strategy proof. The high-budget strategy is height-only;
the low-budget response table is still awaiting a shorter analytic compression.
"""
from collections import defaultdict
from width_five_h5_strategy_reduction import (
    STATES,
    TABLES,
    named_moves,
    find_move,
    play,
    win0,
    heights,
    high_budget_height_move,
    verify_high_budget_height_rule,
)


def initial_low_right_seeds(max_r=9):
    seeds = set()

    # Left starts with V3.
    opening = find_move(0, 0, "V3")
    for r in range(1, max_r + 1):
        board, remaining = play(opening, r)
        assert remaining == r
        for right_name, right_seq in named_moves(board, 1):
            p, q = play(right_seq, remaining)
            if right_name == "H2":
                left_name = "V2" if r == 1 else "S1"
            else:
                left_name = {
                    "S1": "V4",
                    "S2": "S4",
                    "S3": "S1",
                    "S4": "V2",
                    "H1": "S3",
                    "H3": "S2",
                }[right_name]
            left_seq = find_move(p, 0, left_name)
            assert left_seq is not None
            final, rem = play(left_seq, q)
            assert (win0(final, 1) if rem == 0 else TABLES[rem][final, 1])
            seeds.add((final, 1, rem))

    # Right starts; Left replies to each of the seven possible moves.
    right_first_reply = {
        "S1": "S4",
        "S2": "S3",
        "S3": "S2",
        "S4": "S1",
        "H1": "V1",
        "H2": "V3",
        "H3": "V5",
    }
    for r in range(1, max_r + 1):
        for right_name, right_seq in named_moves(0, 1):
            p, q = play(right_seq, r)
            left_seq = find_move(p, 0, right_first_reply[right_name])
            assert left_seq is not None
            final, rem = play(left_seq, q)
            assert (win0(final, 1) if rem == 0 else TABLES[rem][final, 1])
            seeds.add((final, 1, rem))

    return seeds


def high_opening_right_boards():
    """Right-to-move boards after the explicit two-move opening reductions."""
    boards = set()
    opening = find_move(0, 0, "V3")

    for right_name, right_seq in named_moves(play(opening, 10)[0], 1):
        p, q = play(right_seq, 10)
        if right_name == "H2":
            left_name = "S1"
        else:
            left_name = {
                "S1": "V4",
                "S2": "S4",
                "S3": "S1",
                "S4": "V2",
                "H1": "S3",
                "H3": "S2",
            }[right_name]
        left_seq = find_move(p, 0, left_name)
        assert left_seq is not None
        final, _ = play(left_seq, q)
        boards.add(final)

    right_first_reply = {
        "S1": "S4",
        "S2": "S3",
        "S3": "S2",
        "S4": "S1",
        "H1": "V1",
        "H2": "V3",
        "H3": "V5",
    }
    for right_name, right_seq in named_moves(0, 1):
        p, q = play(right_seq, 10)
        left_seq = find_move(p, 0, right_first_reply[right_name])
        assert left_seq is not None
        final, _ = play(left_seq, q)
        boards.add(final)

    return boards


def build_high_graph():
    """Close the high-budget Left rule under all Right replies."""
    winning_heights = {
        heights(board)
        for board, turn in STATES
        if turn == 0 and TABLES[6][board, 0]
    }
    start_right = high_opening_right_boards()
    start_left = set()

    # After the opening reductions, Right moves once. At most four clears
    # have occurred in total, so an initial r>=10 leaves at least six.
    for board in start_right:
        for _, seq in named_moves(board, 1):
            final, _ = play(seq, 10)
            assert heights(final) in winning_heights
            start_left.add(final)

    left_boards = set(start_left)
    right_boards = set()
    queue = list(start_left)

    while queue:
        board = queue.pop()
        h = heights(board)
        assert h in winning_heights
        move_name = high_budget_height_move(h)
        assert move_name is not None
        left_seq = find_move(board, 0, move_name)
        assert left_seq is not None

        right_board, _ = play(left_seq, 10)
        right_boards.add(right_board)

        for _, right_seq in named_moves(right_board, 1):
            next_left, _ = play(right_seq, 10)
            assert heights(next_left) in winning_heights
            if next_left not in left_boards:
                left_boards.add(next_left)
                queue.append(next_left)

    return winning_heights, left_boards, right_boards


def build_low_boundary(winning_heights, high_left_boards):
    """All states reached when a high-rule pair drops r=6..9 below six."""
    boundary = set()
    for board in high_left_boards:
        h = heights(board)
        assert h in winning_heights
        move_name = high_budget_height_move(h)
        left_seq = find_move(board, 0, move_name)
        assert left_seq is not None

        for r in (6, 7, 8, 9):
            right_board, remaining = play(left_seq, r)
            left_wins = (
                win0(right_board, 1)
                if remaining == 0
                else TABLES[remaining][right_board, 1]
            )
            assert left_wins
            for _, right_seq in named_moves(right_board, 1):
                next_left, rem = play(right_seq, remaining)
                if rem <= 5:
                    boundary.add((next_left, 0, rem))
                else:
                    assert heights(next_left) in winning_heights
    return boundary


def synthesize_low_policy(right_seeds, left_seeds):
    """Build a finite state-based policy for all low-budget seeds."""
    right_states = set(right_seeds)
    left_states = set(left_seeds)
    processed_right = set()
    processed_left = set()
    left_policy = {}

    while True:
        todo = sorted(right_states - processed_right)
        if not todo:
            todo_left = sorted(left_states - processed_left)
            if not todo_left:
                break
        else:
            todo_left = []

        while todo:
            board, turn, r = todo.pop()
            if (board, turn, r) in processed_right:
                continue
            processed_right.add((board, turn, r))
            assert turn == 1

            for _, right_seq in named_moves(board, 1):
                p, q = play(right_seq, r)
                if q == 0:
                    assert win0(p, 0)
                else:
                    left_states.add((p, 0, q))
            todo = sorted(right_states - processed_right)

        todo_left = sorted(left_states - processed_left)
        while todo_left:
            board, turn, r = todo_left.pop()
            if (board, turn, r) in processed_left:
                continue
            processed_left.add((board, turn, r))
            assert turn == 0

            if r == 0:
                assert win0(board, 0)
                continue

            candidates = []
            for left_name, left_seq in named_moves(board, 0):
                p, q = play(left_seq, r)
                is_winning = win0(p, 1) if q == 0 else TABLES[q][p, 1]
                if not is_winning:
                    continue

                successor = (p, 1, q)
                clears = min(r, len(left_seq) - 1)
                if q == 0:
                    score = (0, 0, p)
                elif successor in right_states:
                    score = (0, 1, p)
                else:
                    score = (
                        1,
                        p.bit_count(),
                        len(named_moves(p, 1)),
                        -clears,
                        p,
                    )
                candidates.append((score, left_name, successor))

            assert candidates, (board, r)
            candidates.sort(key=lambda item: item[0])
            _, left_name, successor = candidates[0]
            left_policy[board, r] = left_name
            if successor[2] > 0:
                right_states.add(successor)
            todo_left = sorted(left_states - processed_left)

    return right_states, left_states, left_policy


def verify_low_policy(right_states, left_states, left_policy):
    for board, turn, r in right_states:
        assert turn == 1
        for _, right_seq in named_moves(board, 1):
            p, q = play(right_seq, r)
            if q == 0:
                assert win0(p, 0)
            else:
                assert (p, 0, q) in left_states

    for board, turn, r in left_states:
        assert turn == 0
        if r == 0:
            assert win0(board, 0)
            continue
        move_name = left_policy[board, r]
        left_seq = find_move(board, 0, move_name)
        assert left_seq is not None
        p, q = play(left_seq, r)
        if q == 0:
            assert win0(p, 1)
        else:
            assert (p, 1, q) in right_states


def main():
    height_stats = verify_high_budget_height_rule()
    winning_heights, high_left, high_right = build_high_graph()
    boundary = build_low_boundary(winning_heights, high_left)
    low_right = initial_low_right_seeds(9)

    low_right_states, low_left_states, left_policy = synthesize_low_policy(
        low_right, boundary
    )
    verify_low_policy(low_right_states, low_left_states, left_policy)

    print("high-budget winning height vectors:", height_stats[0])
    print("high-budget losing height vectors:", height_stats[1])
    print("high Left-turn board shapes:", len(high_left))
    print("high Right-turn board shapes:", len(high_right))
    print("low initial Right-turn seeds:", len(low_right))
    print("low boundary Left-turn seeds:", len(boundary))
    print("low Right-turn state/budget nodes:", len(low_right_states))
    print("low Left-turn response nodes:", len(low_left_states))
    print("low closure verified: yes")


if __name__ == "__main__":
    main()
