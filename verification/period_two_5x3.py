#!/usr/bin/env python3
"""Exact finite-state verification of the 5x3 non-unbiased period-2 example."""

W, H = 5, 3
N = 1 << (W * H)


def occupied(board, x, y):
    return (board >> (y * W + x)) & 1


def has_run(board):
    for y in range(H):
        for x in range(W - 3):
            if all(occupied(board, x + dx, y) for dx in range(4)):
                return True
    for x in range(W):
        for y in range(H - 3):
            if all(occupied(board, x, y + dy) for dy in range(4)):
                return True
    return False


def compact(board):
    result = 0
    for x in range(W):
        write_y = 0
        for y in range(H):
            if occupied(board, x, y):
                result |= 1 << (write_y * W + x)
                write_y += 1
    return result


def clear_once(board):
    removed = 0
    for y in range(H):
        for x in range(W - 3):
            if all(occupied(board, x + dx, y) for dx in range(4)):
                for dx in range(4):
                    removed |= 1 << (y * W + x + dx)
    for x in range(W):
        for y in range(H - 3):
            if all(occupied(board, x, y + dy) for dy in range(4)):
                for dy in range(4):
                    removed |= 1 << ((y + dy) * W + x)
    if removed == 0:
        return board, False
    return compact(board & ~removed), True


def column_tops(board):
    tops = []
    for x in range(W):
        top = 0
        for y in range(H):
            if occupied(board, x, y):
                top = y + 1
        tops.append(top)
    return tuple(tops)


def drop(board, kind, x):
    if kind == "V":
        pw, ph = 1, 3
    elif kind == "H":
        pw, ph = 3, 1
    elif kind == "S":
        pw, ph = 2, 2
    else:
        raise ValueError(kind)

    tops = column_tops(board)
    y = max(tops[x:x + pw])
    if y + ph > H:
        return None

    result = board
    for dx in range(pw):
        for dy in range(ph):
            result |= 1 << ((y + dy) * W + x + dx)
    return result


def raw_moves(board, turn):
    choices = (
        [("V", x) for x in range(W)] + [("S", x) for x in range(W - 1)]
        if turn == "L"
        else [("H", x) for x in range(W - 2)] + [("S", x) for x in range(W - 1)]
    )
    result = []
    for kind, x in choices:
        child = drop(board, kind, x)
        if child is not None:
            result.append((child, kind, x))
    return result


def play(board, kind, x, remaining):
    child = drop(board, kind, x)
    if child is None:
        raise ValueError("illegal move")
    used = 0
    while used < remaining:
        child, cleared = clear_once(child)
        if not cleared:
            break
        used += 1
    return child, remaining - used


def column_masks(board):
    result = []
    for x in range(W):
        mask = 0
        for y in range(H):
            if occupied(board, x, y):
                mask |= 1 << y
        result.append(mask)
    return tuple(result)


def build_tables():
    all_raw = {
        (board, turn): raw_moves(board, turn)
        for board in range(N)
        for turn in ("L", "R")
    }

    V0 = {}
    order_all = sorted(range(N), key=int.bit_count, reverse=True)
    for board in order_all:
        l_value = any(V0[child][1] for child, _, _ in all_raw[(board, "L")])
        r_value = all(V0[child][0] for child, _, _ in all_raw[(board, "R")])
        V0[board] = (l_value, r_value)

    stable = [board for board in range(N) if not has_run(board)]
    stable_order = sorted(stable, key=int.bit_count, reverse=True)

    transitions = {}
    max_clears = 0
    for board in stable:
        for turn in ("L", "R"):
            options = []
            for child, kind, x in all_raw[(board, turn)]:
                sequence = [child]
                current = child
                while True:
                    current, cleared = clear_once(current)
                    if not cleared:
                        break
                    sequence.append(current)
                max_clears = max(max_clears, len(sequence) - 1)
                options.append((sequence, kind, x))
            transitions[(board, turn)] = options

    assert max_clears <= 2, max_clears
    return V0, stable, stable_order, transitions, max_clears


def compute_Vr(r, previous, stable_order, transitions, V0):
    values = {}
    for board in stable_order:
        turn_values = []
        for turn in ("L", "R"):
            child_values = []
            for sequence, _, _ in transitions[(board, turn)]:
                used = min(r, len(sequence) - 1)
                child = sequence[used]
                remaining = r - used
                if remaining == 0:
                    child_value = V0[child]
                elif used == 0:
                    child_value = values[child]
                else:
                    child_value = previous[remaining][child]
                child_values.append(child_value[1] if turn == "L" else child_value[0])
            turn_values.append(any(child_values) if turn == "L" else all(child_values))
        values[board] = tuple(turn_values)
    return values


def vector_signature(values, stable_order):
    return bytes(
        1 if bit else 0
        for board in stable_order
        for bit in values[board]
    )


def main():
    # Both bottom rows are full at once after the third move, so they clear
    # simultaneously in one elimination pass.
    board, remaining = 0, 1
    board, remaining = play(board, "S", 0, remaining)  # Right S(01)
    board, remaining = play(board, "V", 2, remaining)  # Left V(2)
    board, remaining = play(board, "S", 3, remaining)  # Right S(34)
    A = 1 << 2
    assert board == A, (column_masks(board), column_masks(A))
    assert remaining == 0

    B, _ = play(A, "S", 2, 0)
    assert column_masks(B) == (0, 0, 7, 6, 0)
    assert [(kind, x) for _, kind, x in raw_moves(B, "R")] == [("S", 0)]

    V0, stable, stable_order, transitions, max_clears = build_tables()
    assert len(stable) == 24389
    assert max_clears == 2

    vectors = {0: {board: V0[board] for board in stable}}
    seen = {}
    cycle = None

    for r in range(1, 30):
        current = compute_Vr(r, vectors, stable_order, transitions, V0)
        vectors[r] = current
        if r >= 2:
            pair = (
                vector_signature(vectors[r - 1], stable_order),
                vector_signature(current, stable_order),
            )
            if pair in seen:
                cycle = (seen[pair], r, r - seen[pair])
                break
            seen[pair] = r

    assert cycle == (5, 7, 2), cycle

    for r in range(7):
        values = V0 if r == 0 else vectors[r]
        assert values[A][0] == (r % 2 == 0), (r, values[A])
        assert values[A][1] is False, (r, values[A])
        assert values[B][1] == (r % 2 == 0), (r, values[B])

    print("A is reachable by R:S(01), L:V(2), R:S(34), leaving A with L to move.")
    print("The two full rows clear simultaneously in one elimination pass.")
    print(f"Stable states: {len(stable)} / {N}; maximum clears per move: {max_clears}.")
    print(f"Full stable-state table pair repeats at r={cycle[0]} and r={cycle[1]}; period={cycle[2]}.")
    print("A(r), Left to move: L-win exactly for even r; minimum period 2.")


if __name__ == "__main__":
    main()
