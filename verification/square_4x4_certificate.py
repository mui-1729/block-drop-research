#!/usr/bin/env python3
"""Exploratory finite-state search for the 4x4 block-drop game.

IMPORTANT: Output is conjectural evidence only, not an analytic proof.

partisan: Left={V,S}, Right={S,H}
impartial: both players={V,S,H}

A repeated pair of complete budget-indexed state tables proves eventual
periodicity. Same-budget dependencies are acyclic because a no-clear move
strictly increases the number of occupied cells.
"""
from functools import lru_cache

N = 4


def make_model(impartial: bool):
    lines = []
    for y in range(N):
        for x in range(N - 3):
            lines.append(sum(1 << (y * N + x + j) for j in range(4)))
    for x in range(N):
        for y in range(N - 3):
            lines.append(sum(1 << ((y + j) * N + x) for j in range(4)))
    columns = [sum(1 << (y * N + x) for y in range(N)) for x in range(N)]

    def heights(board: int):
        out = []
        for col in columns:
            occupied = board & col
            out.append((occupied.bit_length() - 1) // N + 1 if occupied else 0)
        return tuple(out)

    def pack_columns(counts):
        board = 0
        for x, count in enumerate(counts):
            for y in range(count):
                board |= 1 << (y * N + x)
        return board

    @lru_cache(None)
    def moves(board: int, turn: int):
        hs = heights(board)
        if turn == 0:
            shapes = [(1, 3), (2, 2)]
            if impartial:
                shapes.append((3, 1))
        else:
            shapes = [(2, 2), (3, 1)]
            if impartial:
                shapes.append((1, 3))

        options = []
        for width, height in shapes:
            for start in range(N - width + 1):
                landing_y = max(hs[start:start + width])
                if landing_y + height > N:
                    continue
                added = 0
                for y in range(landing_y, landing_y + height):
                    for x in range(start, start + width):
                        added |= 1 << (y * N + x)
                current = board | added
                chain = [current]
                while True:
                    removed = 0
                    for line in lines:
                        if current & line == line:
                            removed |= line
                    if not removed:
                        break
                    survivors = current & ~removed
                    current = pack_columns([(survivors & col).bit_count()
                                            for col in columns])
                    chain.append(current)
                options.append(tuple(chain))
        return tuple(options)

    @lru_cache(None)
    def no_clear_win(x, turn: int):
        if turn == 0:
            shapes = [(1, 3), (2, 2)]
            if impartial:
                shapes.append((3, 1))
        else:
            shapes = [(2, 2), (3, 1)]
            if impartial:
                shapes.append((1, 3))

        options = []
        for width, height in shapes:
            for start in range(N - width + 1):
                minimum = min(x[start:start + width])
                if minimum < height:
                    continue
                nxt = list(x)
                for j in range(start, start + width):
                    nxt[j] = minimum - height
                options.append(tuple(nxt))

        if not options:
            return turn == 1
        if turn == 0:
            return any(no_clear_win(nxt, 1) for nxt in options)
        return all(no_clear_win(nxt, 0) for nxt in options)

    return heights, moves, no_clear_win


def classify(left_starts: bool, right_starts: bool) -> str:
    if left_starts and right_starts:
        return "L"
    if not left_starts and not right_starts:
        return "R"
    if left_starts and not right_starts:
        return "N"
    return "P"


def solve(impartial: bool, max_budget: int = 100):
    heights, moves, no_clear_win = make_model(impartial)

    reachable = {(0, 0), (0, 1)}
    todo = list(reachable)
    transitions = {}
    while todo:
        board, turn = todo.pop()
        options = moves(board, turn)
        transitions[(board, turn)] = options
        for chain in options:
            nxt = (chain[-1], 1 - turn)
            if nxt not in reachable:
                reachable.add(nxt)
                todo.append(nxt)

    max_clear_rounds = max(
        (len(chain) - 1
         for options in transitions.values()
         for chain in options),
        default=0,
    )

    order = sorted(reachable,
                   key=lambda state: (-state[0].bit_count(),
                                      state[0], state[1]))

    tables = []
    base = {
        state: no_clear_win(tuple(N - h for h in heights(state[0])),
                            state[1])
        for state in order
    }
    tables.append(base)

    signatures = {}
    repeated_pair = None

    for budget in range(1, max_budget + 1):
        current = {}
        for board, turn in order:
            values = []
            for chain in transitions[(board, turn)]:
                clear_count = len(chain) - 1
                used = min(budget, clear_count)
                next_board = chain[used]
                remaining = budget - used

                if remaining == 0:
                    value = no_clear_win(
                        tuple(N - h for h in heights(next_board)),
                        1 - turn,
                    )
                elif remaining == budget:
                    value = current[(next_board, 1 - turn)]
                else:
                    value = tables[remaining][(next_board, 1 - turn)]
                values.append(value)

            if not values:
                current[(board, turn)] = (turn == 1)
            elif turn == 0:
                current[(board, turn)] = any(values)
            else:
                current[(board, turn)] = all(values)

        tables.append(current)

        if budget >= 2:
            signature = (
                bytes(tables[budget - 1][state] for state in order),
                bytes(current[state] for state in order),
            )
            if signature in signatures:
                repeated_pair = (signatures[signature], budget)
                break
            signatures[signature] = budget

    if repeated_pair is None:
        raise AssertionError("No repeated full-table pair within max_budget")

    return {
        "reachable": reachable,
        "order": order,
        "tables": tables,
        "max_clear_rounds": max_clear_rounds,
        "repeated_pair": repeated_pair,
    }


def main():
    p = solve(impartial=False)
    assert len(p["reachable"]) == 630
    assert p["max_clear_rounds"] == 2
    assert p["repeated_pair"] == (16, 17)
    p_classes = [
        classify(p["tables"][r][(0, 0)], p["tables"][r][(0, 1)])
        for r in range(len(p["tables"]))
    ]
    assert p_classes[:8] == ["L"] * 4 + ["P"] * 4
    assert p_classes[8:16] == ["R"] * 8
    pvec = lambda table: bytes(table[state] for state in p["order"])
    assert pvec(p["tables"][15]) == pvec(p["tables"][16]) == pvec(p["tables"][17])

    u = solve(impartial=True)
    assert len(u["reachable"]) == 910
    assert u["max_clear_rounds"] == 2
    assert u["repeated_pair"] == (29, 62)
    u_classes = [
        classify(u["tables"][r][(0, 0)], u["tables"][r][(0, 1)])
        for r in range(len(u["tables"]))
    ]

    def periodic_class(r):
        if r <= 5:
            return "N"
        if 6 <= r <= 13:
            return "P"
        q = 14 + (r - 14) % 33
        if 14 <= q <= 28 or q == 32 or 36 <= q <= 39:
            return "P"
        if 29 <= q <= 31 or 33 <= q <= 35 or 40 <= q <= 46:
            return "N"
        raise AssertionError(q)

    assert all(actual == periodic_class(r)
               for r, actual in enumerate(u_classes))
    uvec = lambda table: bytes(table[state] for state in u["order"])
    assert (uvec(u["tables"][28]), uvec(u["tables"][29])) == (
        uvec(u["tables"][61]), uvec(u["tables"][62])
    )
    assert all(u_classes[r] == u_classes[r + 33] for r in range(14, 29))

    print("4x4 partizan:")
    print("  reachable stable (board,turn) states:", len(p["reachable"]))
    print("  maximum clear rounds per move:", p["max_clear_rounds"])
    print("  full-table pair repetition:", p["repeated_pair"],
          "(period 1)")
    print("  empty-board outcomes: r=0..3 L, r=4..7 P, r>=8 R")

    print("4x4 impartial:")
    print("  reachable stable (board,turn) states:", len(u["reachable"]))
    print("  maximum clear rounds per move:", u["max_clear_rounds"])
    print("  full-table pair repetition:", u["repeated_pair"],
          "(period 33 from r=29)")
    print("  empty-board outcomes: r=0..5 N, r=6..28 P;")
    print("    from r=14 onward, period 33 with residues:")
    print("    P: 14..28, 32, 36..39; N: 29..31, 33..35, 40..46")
    print("All assertions passed.")


if __name__ == "__main__":
    main()
