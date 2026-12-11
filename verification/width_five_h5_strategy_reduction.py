"""Finite strategy certificate for the 5x5 non-impartial game with clears.

Run from the repository root:
    python verification/width_five_h5_strategy_reduction.py

The script:
1. Rebuilds the exact reachable stable-state graph for 5x5.
2. Checks the r=6,7,8 value-table stabilization.
3. Applies explicit opening reductions for both starters.
4. Constructs a finite response policy from the resulting seeds.
5. Independently checks the policy closure using only the no-clear solver
   at terminal leaves and the listed response map.

This is a computer-assisted finite strategy certificate, not yet a short
hand proof of the residual kernel.
"""
from collections import defaultdict
from functools import lru_cache
from width_five_classification import model


H = 5
packed, model_moves, play, win0 = model(H)

LINES = [15 << (5 * y + i) for y in range(H) for i in range(2)]
LINES += [
    sum(1 << (5 * (y + j) + i) for j in range(4))
    for i in range(5) for y in range(H - 3)
]
COLS = [sum(1 << (5 * y + i) for y in range(H)) for i in range(5)]


def heights(b):
    return tuple(
        ((b & col).bit_length() - 1) // 5 + 1 if b & col else 0
        for col in COLS
    )


def named_moves(b, turn):
    """Return (name, clear-sequence) in the same order as model_moves."""
    a = heights(b)
    pieces = (
        [("V", 1, 3), ("S", 2, 2)]
        if turn == 0 else
        [("S", 2, 2), ("H", 3, 1)]
    )
    out = []
    for name, width, height in pieces:
        for i in range(6 - width):
            y = max(a[i:i + width])
            if y + height > H:
                continue
            board = b | sum(
                ((1 << width) - 1) << (5 * row + i)
                for row in range(y, y + height)
            )
            seq = [board]
            while True:
                removed = 0
                for line in LINES:
                    if board & line == line:
                        removed |= line
                if not removed:
                    break
                board = packed(tuple(
                    ((board & ~removed) & col).bit_count()
                    for col in COLS
                ))
                seq.append(board)
            out.append((f"{name}{i + 1}", tuple(seq)))
    assert [seq for _, seq in out] == model_moves(b, turn)
    return out


def find_move(b, turn, name):
    for candidate, seq in named_moves(b, turn):
        if candidate == name:
            return seq
    return None


def build_tables(max_r=8):
    """Exact finite recurrence, with same-r transitions ordered by occupancy."""
    states = {(0, 0), (0, 1)}
    todo = list(states)
    transitions = {}
    while todo:
        b, turn = todo.pop()
        opts = [seq for _, seq in named_moves(b, turn)]
        transitions[b, turn] = opts
        for seq in opts:
            nxt = (seq[-1], 1 - turn)
            if nxt not in states:
                states.add(nxt)
                todo.append(nxt)

    order = sorted(states, key=lambda q: (-q[0].bit_count(), q))
    base = {q: win0(*q) for q in order}
    tables = [base]
    for r in range(1, max_r + 1):
        current = {}
        for b, turn in order:
            values = []
            for seq in transitions[b, turn]:
                p, remaining = play(seq, r)
                if remaining == 0:
                    value = win0(p, 1 - turn)
                elif remaining == r:
                    value = current[p, 1 - turn]
                else:
                    value = tables[remaining][p, 1 - turn]
                values.append(value)
            current[b, turn] = any(values) if turn == 0 else all(values)
        tables.append(current)
    return states, tables


STATES, TABLES = build_tables(9)
assert len(STATES) == 3496
assert TABLES[6] == TABLES[7] == TABLES[8] == TABLES[9]


def value(board, turn, r):
    return win0(board, turn) if r == 0 else TABLES[r][board, turn]


def opening_seeds():
    """Explicit first-two-move reductions for Left-first and Right-first."""
    seeds = set()

    # Left starts with the central vertical block V3.
    opening = find_move(0, 0, "V3")
    for r in range(1, 9):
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
            assert value(final, 1, rem)
            seeds.add((final, 1, rem))

    # Right starts: Left's reply sends the game into the residual kernel.
    right_first_reply = {
        "S1": "S4",
        "S2": "S3",
        "S3": "S2",
        "S4": "S1",
        "H1": "V1",
        "H2": "V3",
        "H3": "V5",
    }
    for r in range(1, 9):
        for right_name, right_seq in named_moves(0, 1):
            p, q = play(right_seq, r)
            left_seq = find_move(p, 0, right_first_reply[right_name])
            assert left_seq is not None
            final, rem = play(left_seq, q)
            assert value(final, 1, rem)
            seeds.add((final, 1, rem))

    return seeds


def synthesize(seeds):
    """Construct a compact right-turn closure with a deterministic heuristic."""
    winning_right_states = set(seeds)
    processed = set()
    edge_policy = {}

    while True:
        todo = sorted(winning_right_states - processed)
        if not todo:
            break
        board, turn, r = todo[-1]
        processed.add((board, turn, r))
        assert turn == 1

        for right_name, right_seq in named_moves(board, 1):
            p, q = play(right_seq, r)
            if q == 0:
                assert win0(p, 0)
                edge_policy[board, r, right_name] = None
                continue

            candidates = []
            for left_name, left_seq in named_moves(p, 0):
                final, rem = play(left_seq, q)
                is_winning = win0(final, 1) if rem == 0 else TABLES[rem][final, 1]
                if not is_winning:
                    continue

                successor = (final, 1, rem)
                clears_by_left = min(q, len(left_seq) - 1)
                if rem == 0:
                    score = (0, 0, final)
                elif successor in winning_right_states:
                    score = (0, 1, final)
                else:
                    score = (
                        1,
                        final.bit_count(),
                        len(named_moves(final, 1)),
                        -clears_by_left,
                        final,
                    )
                candidates.append((score, left_name, successor))

            assert candidates, (board, r, right_name)
            candidates.sort(key=lambda item: item[0])
            _, left_name, successor = candidates[0]
            edge_policy[board, r, right_name] = left_name
            if successor[2] > 0:
                winning_right_states.add(successor)

    return winning_right_states, edge_policy


def verify_closure(winning_right_states, edge_policy):
    """Check a state-based Left response policy, not just edge-local choices."""
    left_options = defaultdict(set)
    required_left_states = set()

    for board, turn, r in winning_right_states:
        assert turn == 1
        for right_name, right_seq in named_moves(board, 1):
            p, q = play(right_seq, r)
            if q == 0:
                assert win0(p, 0)
                assert edge_policy[board, r, right_name] is None
            else:
                required_left_states.add((p, q))
                response = edge_policy[board, r, right_name]
                assert response is not None
                left_options[p, q].add(response)

    assert set(left_options) == required_left_states

    # A single response is selected for each (board, budget, Left-to-move) state.
    left_policy = {
        state: sorted(options)[0]
        for state, options in left_options.items()
    }

    for (board, r), left_name in left_policy.items():
        seq = find_move(board, 0, left_name)
        assert seq is not None
        final, rem = play(seq, r)
        if rem == 0:
            assert win0(final, 1)
        else:
            assert (final, 1, rem) in winning_right_states

    # Every transition either decreases the clear budget or increases occupancy.
    # Thus (r, 25 - occupied_cells) is a well-founded lexicographic measure.
    return left_policy


LOSING_HEIGHTS = {
    (0, 4, 4, 4, 3),
    (3, 4, 4, 4, 0),
    (3, 4, 4, 4, 3),
    (3, 4, 5, 5, 5),
    (5, 5, 3, 5, 5),
    (5, 5, 5, 4, 3),
}
ALL_HIGH_WIN_MOVES = {
    (3, 3, 4, 4, 4): "S1",
    (3, 3, 5, 5, 3): "S1",
    (3, 5, 5, 3, 3): "S4",
    (4, 4, 4, 3, 3): "S4",
}


def high_budget_height_move(h):
    """Height-only Left move for the stable r>=6 layer."""
    if h in LOSING_HEIGHTS:
        return None
    if all(x >= 3 for x in h):
        return ALL_HIGH_WIN_MOVES[h]

    if h[2] <= 2:
        lower_adjacent = [
            i for i in (1, 3)
            if h[i] <= 2 and h[i] < h[2]
        ]
        if lower_adjacent:
            i = min(lower_adjacent, key=lambda j: (h[j], abs(j - 2), j))
        else:
            i = 2
    else:
        i = min(
            (i for i, x in enumerate(h) if x <= 2),
            key=lambda j: (abs(j - 2), j),
        )
    return f"V{i + 1}"


def verify_high_budget_height_rule():
    """Verify that high-budget Left outcomes and moves depend only on heights."""
    by_height = defaultdict(list)
    for board, turn in STATES:
        if turn == 0:
            by_height[heights(board)].append(board)

    assert len(by_height) == 762
    winning_vectors = 0
    losing_vectors = 0
    winning_boards = 0

    for h, boards in by_height.items():
        values = {
            TABLES[r][board, 0]
            for board in boards
            for r in (6, 7, 8, 9)
        }
        assert len(values) == 1, ("height outcome depends on holes", h, values)
        value = next(iter(values))
        move_name = high_budget_height_move(h)

        if h in LOSING_HEIGHTS:
            assert not value
            assert move_name is None
            losing_vectors += 1
            continue

        assert value
        assert move_name is not None
        winning_vectors += 1
        winning_boards += len(boards)

        for board in boards:
            seq = find_move(board, 0, move_name)
            assert seq is not None, ("height move illegal", h, move_name, board)
            for r in (6, 7, 8, 9):
                final, remaining = play(seq, r)
                successor_wins = (
                    win0(final, 1)
                    if remaining == 0
                    else TABLES[remaining][final, 1]
                )
                assert successor_wins, (
                    "height-only move failed", h, move_name, r, board
                )

    assert winning_vectors == 756
    assert losing_vectors == 6
    return winning_vectors, losing_vectors, winning_boards


def main():
    seeds = opening_seeds()
    winning_right_states, edge_policy = synthesize(seeds)
    left_policy = verify_closure(winning_right_states, edge_policy)
    height_stats = verify_high_budget_height_rule()

    print("stable states:", len(STATES))
    print("r=6..9 tables identical:", TABLES[6] == TABLES[7] == TABLES[8] == TABLES[9])
    print("opening seeds:", len(seeds))
    print("right-turn state/budget nodes:", len(winning_right_states))
    print("distinct right-turn boards:", len({b for b, _, _ in winning_right_states}))
    print("left-turn response nodes:", len(left_policy))
    print("closure verified: yes")
    print("high-budget height vectors (win/lose):", height_stats[:2])
    print("high-budget Left-turn boards covered:", height_stats[2])


if __name__ == "__main__":
    main()
