"""Hybrid all-budget proof certificate for the 5x4 non-impartial game.

Run from the repository root:
    python verification/width_five_by_four_nonimpartial_hybrid.py

For r>=10, Right has a short height-only strategy with 18 explicit exceptional
height patterns. Its invariant is the set of 743 Right-winning right-turn height
vectors. For r>=14, each Right+Left pair consumes at most four clears, so the
invariant repeats with at least ten clears remaining.

For r=10..13, the same high rule reaches a finite boundary at r<=9.
For initial r=8,9 and this boundary, a finite Right response closure is built
and independently checked.
"""
from collections import defaultdict, Counter
from functools import lru_cache


W = 5
H = 4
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


def heights(board):
    return tuple(
        ((board & col).bit_length() - 1) // W + 1 if board & col else 0
        for col in COLS
    )


def moves(board, turn):
    a = heights(board)
    pieces = (("V", 1, 3), ("S", 2, 2)) if turn == 0 else (("S", 2, 2), ("H", 3, 1))
    out = []
    for name, width, height in pieces:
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


def play(seq, r):
    used = min(r, len(seq) - 1)
    return seq[used], r - used


@lru_cache(None)
def no_clear_win(free_heights, turn):
    """True iff Left wins when no further clears are available."""
    options = []
    pieces = (("V", 1, 3), ("S", 2, 2)) if turn == 0 else (("S", 2, 2), ("H", 3, 1))
    for name, width, height in pieces:
        for i in range(W - width + 1):
            if name == "V":
                if free_heights[i] >= 3:
                    nxt = list(free_heights)
                    nxt[i] -= 3
                    options.append(tuple(nxt))
            else:
                m = min(free_heights[i:i + width])
                if m >= height:
                    nxt = list(free_heights)
                    for j in range(i, i + width):
                        nxt[j] = m - height
                    options.append(tuple(nxt))

    if turn == 0:
        return any(no_clear_win(nxt, 1) for nxt in options)
    return all(no_clear_win(nxt, 0) for nxt in options)


def no_clear_board_win(board, turn):
    return no_clear_win(tuple(H - x for x in heights(board)), turn)


def build_tables(max_r=13):
    states = {(0, 0), (0, 1)}
    todo = list(states)
    transitions = {}

    while todo:
        board, turn = todo.pop()
        seqs = [seq for _, _, seq in moves(board, turn)]
        transitions[board, turn] = seqs
        for seq in seqs:
            nxt = (seq[-1], 1 - turn)
            if nxt not in states:
                states.add(nxt)
                todo.append(nxt)

    order = sorted(states, key=lambda state: (-state[0].bit_count(), state))
    tables = [{
        state: no_clear_board_win(state[0], state[1])
        for state in order
    }]

    for r in range(1, max_r + 1):
        current = {}
        for board, turn in order:
            children = []
            for seq in transitions[board, turn]:
                clears = len(seq) - 1
                if r < clears:
                    p = seq[r]
                    child = no_clear_board_win(p, 1 - turn)
                else:
                    p = seq[-1]
                    remaining = r - clears
                    if remaining == 0:
                        child = no_clear_board_win(p, 1 - turn)
                    elif clears == 0:
                        child = current[p, 1 - turn]
                    else:
                        child = tables[remaining][p, 1 - turn]
                children.append(child)
            current[board, turn] = any(children) if turn == 0 else all(children)
        tables.append(current)

    return states, order, transitions, tables


def legal_right_moves(h):
    legal_s = [
        ("S", i + 1)
        for i in range(4)
        if max(h[i], h[i + 1]) <= 2
    ]
    legal_h = [
        ("H", i + 1)
        for i in range(3)
        if max(h[i:i + 3]) <= 3
    ]
    return legal_s, legal_h


def right_height_move(h):
    legal_s, legal_h = legal_right_moves(h)
    h2_legal = ("H", 2) in legal_h

    if h2_legal:
        if h[0] == 3 and h[1] == 3 and h[4] == 0 and h[2] <= 2 and h[3] <= 2:
            return ("H", 1)
        if h[3] == 3 and h[4] == 3 and h[0] == 0 and h[1] <= 2 and h[2] <= 2:
            return ("H", 3)
        if h == (0, 3, 3, 0, 0):
            return ("H", 1)
        if h == (0, 0, 3, 3, 0):
            return ("H", 3)
        return ("H", 2)

    if legal_h:
        return legal_h[0]
    if legal_s:
        return legal_s[0]
    return None


def synthesize_right_policy(tables, right_seeds):
    right_states = set(right_seeds)
    left_states = set()
    processed_right = set()
    processed_left = set()
    right_policy = {}

    while True:
        todo_right = sorted(right_states - processed_right)
        if not todo_right:
            todo_left = sorted(left_states - processed_left)
            if not todo_left:
                break

        while todo_right:
            board, turn, r = todo_right.pop()
            if (board, turn, r) in processed_right:
                continue
            processed_right.add((board, turn, r))
            assert turn == 1

            candidates = []
            for name, i, seq in moves(board, 1):
                p, q = play(seq, r)
                child = no_clear_board_win(p, 0) if q == 0 else tables[q][p, 0]
                if child:
                    continue

                successor = (p, 0, q)
                clears = min(r, len(seq) - 1)
                if q == 0:
                    score = (0, 0, p)
                elif (p, 1, q) in right_states:
                    score = (0, 1, p)
                else:
                    score = (1, p.bit_count(), len(moves(p, 0)), -clears, p)
                candidates.append((score, name, i, successor))

            assert candidates, ("no winning Right move", heights(board), r)
            candidates.sort(key=lambda item: item[0])
            _, name, i, successor = candidates[0]
            right_policy[board, r] = (name, i)
            if successor[2] > 0:
                left_states.add(successor)

            todo_right = sorted(right_states - processed_right)

        todo_left = sorted(left_states - processed_left)
        while todo_left:
            board, turn, r = todo_left.pop()
            if (board, turn, r) in processed_left:
                continue
            processed_left.add((board, turn, r))
            assert turn == 0
            assert not (no_clear_board_win(board, 0) if r == 0 else tables[r][board, 0])

            # Every Left move must keep Right in a winning right-turn state.
            for _, _, seq in moves(board, 0):
                p, q = play(seq, r)
                child = no_clear_board_win(p, 1) if q == 0 else tables[q][p, 1]
                assert not child, ("Left escape", heights(board), r, q, heights(p))
                if q > 0:
                    right_states.add((p, 1, q))

            todo_left = sorted(left_states - processed_left)

    return right_states, left_states, right_policy


def verify_right_policy(tables, right_states, left_states, right_policy):
    for board, turn, r in right_states:
        assert turn == 1
        name, i = right_policy[board, r]
        seq = next(
            (seq for n, j, seq in moves(board, 1) if (n, j) == (name, i)),
            None,
        )
        assert seq is not None
        p, q = play(seq, r)
        if q == 0:
            assert not no_clear_board_win(p, 0)
        else:
            assert (p, 0, q) in left_states

    for board, turn, r in left_states:
        assert turn == 0
        if r == 0:
            assert not no_clear_board_win(board, 0)
            continue
        for _, _, seq in moves(board, 0):
            p, q = play(seq, r)
            if q == 0:
                assert not no_clear_board_win(p, 1)
            else:
                assert (p, 1, q) in right_states


def main():
    states, order, transitions, tables = build_tables(13)
    assert len(states) == 2831
    assert tables[10] == tables[11] == tables[12] == tables[13]

    by_height = defaultdict(list)
    for board, turn in states:
        if turn == 1:
            by_height[heights(board)].append(board)

    right_winning_heights = {
        h for h, boards in by_height.items()
        if all(not tables[10][board, 1] for board in boards)
    }
    left_winning_heights = {
        h for h, boards in by_height.items()
        if all(tables[10][board, 1] for board in boards)
    }
    assert len(by_height) == 750
    assert len(right_winning_heights) == 743
    assert len(left_winning_heights) == 7
    assert len(right_winning_heights) + len(left_winning_heights) == len(by_height)

    # The opening move H2 is available after either player starts.
    assert heights(0) in right_winning_heights
    assert right_height_move(heights(0)) == ("H", 2)
    for _, _, opening_seq in moves(0, 0):
        opening_board, opening_rem = play(opening_seq, 14)
        assert opening_rem == 14
        assert heights(opening_board) in right_winning_heights
        assert right_height_move(heights(opening_board)) == ("H", 2)

    # The height-only Right move is common to all board masks with a given
    # right-winning height vector, and is winning for r=10,11,12,13.
    for h in right_winning_heights:
        move = right_height_move(h)
        assert move is not None
        for board in by_height[h]:
            seq = next(
                (seq for n, i, seq in moves(board, 1) if (n, i) == move),
                None,
            )
            assert seq is not None, (h, move)
            for r in (10, 11, 12, 13):
                p, q = play(seq, r)
                child = no_clear_board_win(p, 0) if q == 0 else tables[q][p, 0]
                assert not child, (h, move, r, q, heights(p))

    # The high-budget invariant: after Right's rule and any Left reply,
    # the next Right-turn height vector remains in the 743-vector set.
    high_right_boards = {
        board for board, turn in states
        if turn == 1 and heights(board) in right_winning_heights
    }
    high_left_boards = set()
    for board in high_right_boards:
        h = heights(board)
        move = right_height_move(h)
        right_seq = next(seq for n, i, seq in moves(board, 1) if (n, i) == move)
        left_board, _ = play(right_seq, 14)
        high_left_boards.add(left_board)
        for _, _, left_seq in moves(left_board, 0):
            next_right, _ = play(left_seq, 14)
            assert heights(next_right) in right_winning_heights

    # Boundary states where a high-rule pair, starting with r=10..13,
    # leaves at most nine clears.
    boundary = set()
    for board in high_right_boards:
        move = right_height_move(heights(board))
        right_seq = next(seq for n, i, seq in moves(board, 1) if (n, i) == move)
        for r in (10, 11, 12, 13):
            left_board, rem1 = play(right_seq, r)
            for _, _, left_seq in moves(left_board, 0):
                next_right, rem2 = play(left_seq, rem1)
                if rem2 <= 9:
                    boundary.add((next_right, 1, rem2))
                else:
                    assert heights(next_right) in right_winning_heights

    # Initial r=8,9 seeds for both starting players.
    low_seeds = {(0, 1, 8), (0, 1, 9)}
    for r in (8, 9):
        for _, _, seq in moves(0, 0):
            board, rem = play(seq, r)
            assert rem == r
            low_seeds.add((board, 1, rem))

    assert len(high_right_boards) == 1149
    assert len(high_left_boards) == 917
    assert len(boundary) == 1450
    assert len(low_seeds) == 20

    right_states, left_states, right_policy = synthesize_right_policy(
        tables, low_seeds | boundary
    )
    assert len(right_states) == 5668
    assert len(left_states) == 2089
    verify_right_policy(tables, right_states, left_states, right_policy)

    print("stable board-turn states:", len(states))
    print("right-winning height vectors:", len(right_winning_heights))
    print("left-winning right-turn height vectors:", len(left_winning_heights))
    print("high Right-turn board invariant:", len(high_right_boards))
    print("high Left-turn board shapes:", len(high_left_boards))
    print("low initial seeds:", len(low_seeds))
    print("low boundary states:", len(boundary))
    print("low Right-turn strategy nodes:", len(right_states))
    print("low Left-turn closure nodes:", len(left_states))
    print("finite closure verified: yes")


if __name__ == "__main__":
    main()
