"""Exact period verification for the 5x5 impartial game.

Run from the repository root:
    python verification/impartial_5x5_period.py

The script builds the stable-board graph, solves the no-clear game on height
vectors, and computes the shared-clear recurrence. It verifies:
- the empty 5x5 board is P at r=5;
- its outcome sequence has minimal eventual period 930 from r=337;
- the complete stable-state value table has minimal period 930 from r=365.

A move can trigger at most two clears, so the full value table is determined
recursively by the previous two tables (with no-clear transitions evaluated
in decreasing order of occupied cells).
"""
from functools import lru_cache


W = 5
H = 5
COLS = [sum(1 << (W * y + i) for y in range(H)) for i in range(W)]
LINES = [15 << (W * y + i) for y in range(H) for i in range(W - 3)]
LINES += [
    sum(1 << (W * (y + j) + i) for j in range(4))
    for i in range(W) for y in range(H - 3)
]


def pack(heights):
    return sum(
        1 << (W * y + i)
        for i, height in enumerate(heights)
        for y in range(height)
    )


def column_heights(board):
    return tuple(
        ((board & col).bit_length() - 1) // W + 1 if board & col else 0
        for col in COLS
    )


def moves(board):
    """All impartial placements, with the board after each successive clear."""
    a = column_heights(board)
    out = []
    for name, width, height in (("V", 1, 3), ("S", 2, 2), ("H", 3, 1)):
        for i in range(W - width + 1):
            y = max(a[i:i + width])
            if y + height > H:
                continue
            placed = board | sum(
                ((1 << width) - 1) << (W * row + i)
                for row in range(y, y + height)
            )
            seq = [placed]
            current = placed
            while True:
                removed = 0
                for line in LINES:
                    if current & line == line:
                        removed |= line
                if not removed:
                    break
                current = pack(tuple(
                    ((current & ~removed) & col).bit_count()
                    for col in COLS
                ))
                seq.append(current)
            out.append((name, i + 1, tuple(seq)))
    return out


@lru_cache(None)
def no_clear_win(free_heights):
    """Normal-play impartial value when no more clears are allowed."""
    options = []

    for i in range(W):
        if free_heights[i] >= 3:
            nxt = list(free_heights)
            nxt[i] -= 3
            options.append(tuple(nxt))

    for i in range(W - 1):
        m = min(free_heights[i], free_heights[i + 1])
        if m >= 2:
            nxt = list(free_heights)
            nxt[i] = nxt[i + 1] = m - 2
            options.append(tuple(nxt))

    for i in range(W - 2):
        m = min(free_heights[i:i + 3])
        if m >= 1:
            nxt = list(free_heights)
            for j in range(i, i + 3):
                nxt[j] = m - 1
            options.append(tuple(nxt))

    return any(not no_clear_win(nxt) for nxt in options)


def no_clear_board_win(board):
    occupied_heights = column_heights(board)
    return no_clear_win(tuple(H - x for x in occupied_heights))


def build_stable_graph():
    states = {0}
    todo = [0]
    transitions = {}

    while todo:
        board = todo.pop()
        sequences = [seq for _, _, seq in moves(board)]
        transitions[board] = sequences
        for seq in sequences:
            endpoint = seq[-1]
            if endpoint not in states:
                states.add(endpoint)
                todo.append(endpoint)

    order = sorted(states, key=lambda board: (-board.bit_count(), board))
    state_id = {board: i for i, board in enumerate(order)}
    transition_rows = []

    for board in order:
        row = []
        for seq in transitions[board]:
            assert seq[-1] in state_id
            row.append((len(seq) - 1, seq))
        transition_rows.append(row)

    return order, state_id, transition_rows


def compute_tables(max_r):
    order, state_id, transition_rows = build_stable_graph()
    n = len(order)

    base = bytearray(n)
    for i, board in enumerate(order):
        base[i] = 1 if no_clear_board_win(board) else 0

    tables = [base]
    for r in range(1, max_r + 1):
        current = bytearray(n)
        for i, board in enumerate(order):
            can_win = False
            for clears, seq in transition_rows[i]:
                if r < clears:
                    child = no_clear_board_win(seq[r])
                else:
                    endpoint = seq[-1]
                    remaining = r - clears
                    if remaining == 0:
                        child = no_clear_board_win(endpoint)
                    elif clears == 0:
                        child = bool(current[state_id[endpoint]])
                    else:
                        child = bool(tables[remaining][state_id[endpoint]])

                if not child:
                    can_win = True
                    break
            current[i] = 1 if can_win else 0
        tables.append(current)

    return order, state_id, tables


def proper_divisors(n):
    return [d for d in range(1, n) if n % d == 0]


def main():
    period = 930
    empty_preperiod = 337
    table_preperiod = 365
    max_r = 1296

    order, state_id, tables = compute_tables(max_r)
    assert len(order) == 3993

    empty_values = [bool(table[state_id[0]]) for table in tables]
    assert empty_values[5] is False  # P at r=5.

    # The full state-table recurrence is deterministic of order two.
    # Equality at two consecutive indices proves the period forever.
    assert tables[table_preperiod] == tables[table_preperiod + period]
    assert tables[table_preperiod + 1] == tables[table_preperiod + period + 1]
    assert tables[table_preperiod - 1] != tables[table_preperiod - 1 + period]

    # The first 28 terms before the full-table cycle already align with it.
    for r in range(empty_preperiod, table_preperiod):
        assert empty_values[r] == empty_values[r + period]
    assert empty_values[empty_preperiod - 1] != empty_values[empty_preperiod - 1 + period]

    # The 930-term empty-board cycle has no proper divisor as a period.
    empty_cycle = empty_values[empty_preperiod:empty_preperiod + period]
    assert len(empty_cycle) == period
    for d in proper_divisors(period):
        assert any(
            empty_cycle[i] != empty_cycle[i + d]
            for i in range(period - d)
        )

    # The full 930-table cycle is also minimal.
    full_cycle = tables[table_preperiod:table_preperiod + period]
    for d in proper_divisors(period):
        assert any(
            full_cycle[i] != full_cycle[i + d]
            for i in range(period - d)
        )

    wins = sum(empty_cycle)
    losses = period - wins
    print("stable board states:", len(order))
    print("r=5:", "N" if empty_values[5] else "P")
    print("empty-board eventual period:", period)
    print("empty-board preperiod:", empty_preperiod)
    print("full-table eventual period:", period)
    print("full-table preperiod:", table_preperiod)
    print("minimal period verified:", True)
    print("cycle counts (N/P):", wins, losses)


if __name__ == "__main__":
    main()
