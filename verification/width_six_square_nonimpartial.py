#!/usr/bin/env python3
"""Finite-state recurrence verifier for the 6x6 non-impartial block-drop game.

Rules are read from RULES.md:
  Left: vertical 1x3 and square 2x2.
  Right: horizontal 3x1 and square 2x2.
  After each move, while the remaining clear budget is positive, remove
  simultaneously every cell belonging to a horizontal or vertical run of
  at least four occupied cells, then compact each column downward.

The program builds the complete state graph reachable from the empty board
when every available clear in a move is processed. It independently evaluates
the no-clear game on column free-height vectors, then computes the exact
left-win indicator for each reachable state and clear budget.

This is a finite-state computer-assisted proof certificate. The resulting
policy has not yet been compressed to a short hand proof.
"""
from __future__ import annotations

from collections import Counter, deque
from functools import lru_cache
import argparse
import hashlib


def make_no_clear_solver(width: int, height: int):
    """Return exact left-win evaluator for the no-clear game."""

    @lru_cache(maxsize=None)
    def win(free: tuple[int, ...], turn: int) -> bool:
        # turn 0 = Left; turn 1 = Right. The value always means "Left wins".
        shapes = ((1, 3), (2, 2)) if turn == 0 else ((2, 2), (3, 1))
        legal_children = []
        for span, block_height in shapes:
            for start in range(width - span + 1):
                landing = min(free[start : start + span])
                if landing < block_height:
                    continue
                nxt = list(free)
                for col in range(start, start + span):
                    nxt[col] = landing - block_height
                legal_children.append(win(tuple(nxt), 1 - turn))

        if turn == 0:
            return any(legal_children)
        return all(legal_children)

    return win


def run(width: int, height: int, layers_to_compute: int = 7, verbose: bool = True):
    if width < 4 or height < 4 or width * height > 63:
        raise ValueError("Require width,height >= 4 and width*height <= 63.")

    # Overlapping length-four segments ensure a run longer than four is
    # removed in its entirety.
    segments: list[int] = []
    for y in range(height):
        for x in range(width - 3):
            segments.append(sum(1 << (y * width + x + j) for j in range(4)))
    for x in range(width):
        for y in range(height - 3):
            segments.append(sum(1 << ((y + j) * width + x) for j in range(4)))

    def top_heights(board: int) -> tuple[int, ...]:
        result = []
        for x in range(width):
            top = 0
            for y in range(height):
                if board & (1 << (y * width + x)):
                    top = y + 1
            result.append(top)
        return tuple(result)

    def compact(board: int) -> int:
        result = 0
        for x in range(width):
            y2 = 0
            for y in range(height):
                if board & (1 << (y * width + x)):
                    result |= 1 << (y2 * width + x)
                    y2 += 1
        return result

    def clear_once(board: int) -> int | None:
        remove = 0
        for segment in segments:
            if board & segment == segment:
                remove |= segment
        if remove == 0:
            return None
        return compact(board & ~remove)

    def drop(board: int, name: str, start: int) -> int | None:
        if name == "V":
            span, block_height = 1, 3
        elif name == "S":
            span, block_height = 2, 2
        elif name == "H":
            span, block_height = 3, 1
        else:
            raise ValueError(name)
        tops = top_heights(board)
        landing = max(tops[start : start + span])
        if landing + block_height > height:
            return None
        result = board
        for y in range(landing, landing + block_height):
            for x in range(start, start + span):
                result |= 1 << (y * width + x)
        return result

    def legal_moves(board: int, turn: int):
        names = ("V", "S") if turn == 0 else ("S", "H")
        for name in names:
            span = 1 if name == "V" else (2 if name == "S" else 3)
            for start in range(width - span + 1):
                result = drop(board, name, start)
                if result is not None:
                    yield name, start, result

    # Each transition stores the fully cleared successor and all intermediate
    # masks after 0,1,...,k clear events. If the budget expires early, the
    # corresponding intermediate mask is evaluated by the no-clear solver.
    states: list[tuple[int, int]] = [(0, 0), (0, 1)]
    state_id = {(0, 0): 0, (0, 1): 1}
    transitions: list[list[tuple[int, int, tuple[int, ...], str, int]]] = []
    queue = deque((0, 1))
    clear_count_by_edge = Counter()
    max_clears = 0

    while queue:
        index = queue.popleft()
        board, turn = states[index]
        outgoing = []
        for name, start, placed in legal_moves(board, turn):
            parts = [placed]
            current = placed
            while True:
                next_board = clear_once(current)
                if next_board is None:
                    break
                current = next_board
                parts.append(current)
            clears = len(parts) - 1
            max_clears = max(max_clears, clears)
            clear_count_by_edge[clears] += 1

            successor = (current, 1 - turn)
            if successor not in state_id:
                state_id[successor] = len(states)
                states.append(successor)
                queue.append(state_id[successor])
            outgoing.append((state_id[successor], clears, tuple(parts), name, start))
        transitions.append(outgoing)

    if len(transitions) != len(states):
        raise AssertionError("State graph construction did not process every state.")

    # With no clears, the game depends only on the free height above each
    # column's topmost occupied cell, even when the board contains holes.
    no_clear_win = make_no_clear_solver(width, height)

    def no_clear_board_win(board: int, turn: int) -> bool:
        free = tuple(height - top for top in top_heights(board))
        return no_clear_win(free, turn)

    # A zero-clear move strictly increases occupied-cell count. Same-budget
    # dependencies are therefore acyclic and are evaluated in descending
    # occupied-cell order.
    order = sorted(
        range(len(states)),
        key=lambda i: (-states[i][0].bit_count(), i),
    )

    tables: list[list[bool]] = [
        [no_clear_board_win(board, turn) for board, turn in states]
    ]

    def compute_layer(r: int) -> list[bool]:
        current = [False] * len(states)
        for index in order:
            _board, turn = states[index]
            outgoing = transitions[index]
            if not outgoing:
                current[index] = (turn == 1)
                continue

            child_values = []
            for successor, clears, parts, _name, _start in outgoing:
                if clears == 0:
                    value = current[successor]
                elif clears <= r:
                    value = tables[r - clears][successor]
                else:
                    # The budget runs out during the clear chain. No further
                    # clears are allowed, so use the exact no-clear evaluator.
                    value = no_clear_board_win(parts[r], 1 - turn)
                child_values.append(value)

            current[index] = any(child_values) if turn == 0 else all(child_values)
        return current

    for r in range(1, layers_to_compute + 1):
        tables.append(compute_layer(r))

    turn_counts = Counter(turn for _board, turn in states)
    terminal_counts = Counter(
        turn for i, (_board, turn) in enumerate(states) if not transitions[i]
    )
    true_counts = [sum(layer) for layer in tables]
    empty_left = [int(layer[state_id[(0, 0)]]) for layer in tables]
    empty_right = [int(layer[state_id[(0, 1)]]) for layer in tables]

    canonical_order = sorted(range(len(states)), key=lambda i: (states[i][0], states[i][1]))
    state_payload = b"".join(
        board.to_bytes(8, "little") + bytes((turn,))
        for board, turn in sorted(states)
    )
    edge_records = []
    for source, outgoing in enumerate(transitions):
        source_state = states[source]
        for successor, clears, parts, name, start in outgoing:
            edge_records.append((
                source_state, states[successor], name, start, clears, parts
            ))
    edge_records.sort()
    edge_payload = repr(edge_records).encode("ascii")
    table_hashes = [
        hashlib.sha256(bytes(int(layer[i]) for i in canonical_order)).hexdigest()
        for layer in tables
    ]
    state_hash = hashlib.sha256(state_payload).hexdigest()
    edge_hash = hashlib.sha256(edge_payload).hexdigest()

    opening_values = {}
    for turn in (0, 1):
        opening_values[turn] = []
        for r in range(layers_to_compute + 1):
            opening_values[turn].append([
                (name, start, tables[r][successor])
                for successor, clears, _parts, name, start in transitions[state_id[(0, turn)]]
                if clears == 0
            ])

    if verbose:
        print(f"board={width}x{height}")
        print(f"reachable states (with turn)={len(states)}")
        print(f"states by turn: Left={turn_counts[0]}, Right={turn_counts[1]}")
        print(f"transitions={sum(map(len, transitions))}")
        print(f"transitions by clear events={dict(sorted(clear_count_by_edge.items()))}")
        print(f"maximum clear events in one move={max_clears}")
        print(f"no-clear height states memoized={no_clear_win.cache_info().currsize}")
        print(f"terminal states by turn: Left={terminal_counts[0]}, Right={terminal_counts[1]}")
        print(f"state graph SHA256={state_hash}")
        print(f"transition graph SHA256={edge_hash}")
        print("full state-vector SHA256 by r=" + str(table_hashes))
        print("left-winning states by r=" + str(true_counts))
        print("empty board, Left to move=" + str(empty_left))
        print("empty board, Right to move=" + str(empty_right))

    return {
        "states": states,
        "state_id": state_id,
        "transitions": transitions,
        "tables": tables,
        "max_clears": max_clears,
        "terminal_counts": terminal_counts,
        "true_counts": true_counts,
        "empty_left": empty_left,
        "empty_right": empty_right,
        "no_clear_states": no_clear_win.cache_info().currsize,
        "opening_values": opening_values,
        "no_clear_board_win": no_clear_board_win,
        "state_hash": state_hash,
        "edge_hash": edge_hash,
        "table_hashes": table_hashes,
    }


def self_test():
    expected = {
        (4, 4): ((1, 1), (1, 1), (1, 1), (1, 1), (0, 1), (0, 1), (0, 1), (0, 1), (0, 0)),
        (5, 5): ((0, 0), (1, 1), (1, 1), (1, 1), (1, 1), (1, 1), (1, 1), (1, 1)),
        (6, 6): ((1, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0)),
    }
    for dims, want in expected.items():
        result = run(*dims, layers_to_compute=len(want) - 1, verbose=False)
        got = tuple(zip(result["empty_left"], result["empty_right"]))
        if got != want:
            raise AssertionError(f"{dims}: expected {want}, got {got}")
        if result["max_clears"] != 2:
            raise AssertionError(f"{dims}: expected max two clears, got {result['max_clears']}")
        print(f"PASS {dims[0]}x{dims[1]}: {got}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int, default=6)
    parser.add_argument("--height", type=int, default=6)
    parser.add_argument("--layers", type=int, default=7)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        result = run(args.width, args.height, args.layers)
        if (args.width, args.height) == (6, 6):
            if result["max_clears"] != 2:
                raise AssertionError("The two-clear recurrence bound failed.")
            if result["terminal_counts"][1] != 0:
                raise AssertionError("A reachable Right-to-move terminal state exists.")
            if args.layers >= 7:
                if not all(not value for r in (5, 6, 7) for value in result["tables"][r]):
                    raise AssertionError("The full state vector is not zero at r=5,6,7.")
                print("PASS: W_5 = W_6 = W_7 = 0 on every reachable state.")
                print("PASS: the all-zero vector is a fixed point (no Right terminal states).")

                left_r0 = [
                    (name, start, value)
                    for name, start, value in result["opening_values"][0][0]
                    if value
                ]
                right_r0 = [
                    (name, start, value)
                    for name, start, value in result["opening_values"][1][0]
                    if not value
                ]
                if left_r0 != [("S", 2, True)]:
                    raise AssertionError(f"Unexpected r=0 Left winning openings: {left_r0}")
                if not any(name == "H" and start == 0 for name, start, _ in right_r0):
                    raise AssertionError("Right has no verified winning opening H1 at r=0.")

                for r in range(1, 8):
                    left_children = [
                        value for _name, _start, value in result["opening_values"][0][r]
                    ]
                    if any(left_children):
                        raise AssertionError(f"A Left opening is winning at r={r}.")
                    right_s1 = next(
                        (
                            value
                            for name, start, value in result["opening_values"][1][r]
                            if name == "S" and start == 0
                        ),
                        None,
                    )
                    if right_s1 is not False:
                        raise AssertionError(f"Right's S1 opening is not winning at r={r}.")

                # A compact right reply to every possible first move by Left.
                # H positions are 1-based in the proof note.
                for r in range(1, 8):
                    for name, start, _value in result["opening_values"][0][r]:
                        if name == "V":
                            h_start = (start + 1) // 2
                        else:
                            if start in (0, 1):
                                h_start = 3
                            elif start == 2:
                                h_start = 1 if r == 2 else 0
                            else:
                                h_start = 0
                        left_opening = next(
                            m for m in result["transitions"][result["state_id"][(0, 0)]]
                            if m[3] == name and m[4] == start
                        )
                        right_state = left_opening[0]
                        reply = next(
                            (
                                m for m in result["transitions"][right_state]
                                if m[3] == "H" and m[4] == h_start
                            ),
                            None,
                        )
                        if reply is None:
                            raise AssertionError(
                                f"Missing response H{h_start + 1} after {name}{start + 1}."
                            )
                        successor, clears, parts, _reply_name, _reply_start = reply
                        if clears > 1:
                            raise AssertionError(
                                "A prescribed opening H reply clears more than once."
                            )
                        if clears == 0:
                            child = result["tables"][r][successor]
                        elif clears <= r:
                            child = result["tables"][r - clears][successor]
                        else:
                            child = result["no_clear_board_win"](parts[r], 0)
                        if child:
                            raise AssertionError(
                                f"Reply H{h_start + 1} fails after {name}{start + 1} at r={r}."
                            )

                print("PASS: at r=0 Left's unique winning opening is central S3; Right can win with H1.")
                print("Right response after Left's first move (1-based positions):")
                print("  V1->H1, V2->H2, V3->H2, V4->H3, V5->H3, V6->H4")
                print("  S1->H4, S2->H4, S3->H1 (except r=2: H2), S4->H1, S5->H1")
                print("PASS: for r=1..7 every Left opening loses; this H-response rule defeats all 11 openings.")
                print("PASS: Right can open with S1 for every r>=1.")
                print("CONCLUSION: empty 6x6 is N at r=0 and R for every finite r>=1.")


if __name__ == "__main__":
    main()
