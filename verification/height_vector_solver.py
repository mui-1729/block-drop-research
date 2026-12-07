#!/usr/bin/env python3
"""Exact solver for the no-clear free-height-vector game.

Coordinates are remaining empty heights. This script checks finite boxes only;
it does not prove an unbounded height-barrier theorem.
"""

from functools import lru_cache
from itertools import product
import argparse


def moves(state, turn):
    w = len(state)
    if turn == "L":
        for i, x in enumerate(state):
            if x >= 3:
                nxt = list(state)
                nxt[i] -= 3
                yield tuple(nxt), f"V{i}"
        for i in range(w - 1):
            m = min(state[i], state[i + 1])
            if m >= 2:
                nxt = list(state)
                nxt[i] = nxt[i + 1] = m - 2
                yield tuple(nxt), f"S{i}{i+1}"
    else:
        for i in range(w - 2):
            m = min(state[i:i + 3])
            if m >= 1:
                nxt = list(state)
                nxt[i:i + 3] = [m - 1] * 3
                yield tuple(nxt), f"H{i}{i+1}{i+2}"
        for i in range(w - 1):
            m = min(state[i], state[i + 1])
            if m >= 2:
                nxt = list(state)
                nxt[i] = nxt[i + 1] = m - 2
                yield tuple(nxt), f"S{i}{i+1}"


@lru_cache(None)
def left_wins(state, turn):
    options = [nxt for nxt, _ in moves(state, turn)]
    if turn == "L":
        return any(left_wins(nxt, "R") for nxt in options)
    return all(left_wins(nxt, "L") for nxt in options)


def check_width2_r0():
    for h in range(61):
        got = (left_wins((h, h), "L"), left_wins((h, h), "R"))
        if h in (0, 1, 5):
            expected = (False, True)   # P
        elif h in (2, 3, 7):
            expected = (True, False)   # N
        else:
            expected = (True, True)    # L
        assert got == expected, (h, got, expected)
    print("width 2, r=0: classification matches for h=0..60")


def check_width4_barrier():
    checked = 0
    for state in product(range(6, 13), repeat=4):
        assert left_wins(state, "L"), ("L-turn counterexample", state)
        assert left_wins(state, "R"), ("R-turn counterexample", state)
        checked += 1
    print(f"width 4 barrier M4=6: {checked} states checked in [6,12]^4")


def check_width5_barrier(max_coordinate):
    checked = 0
    for state in product(range(9, max_coordinate + 1), repeat=5):
        assert left_wins(state, "L"), ("L-turn counterexample", state)
        assert left_wins(state, "R"), ("R-turn counterexample", state)
        checked += 1

    central_checked = 0
    for state in product(range(9, max_coordinate + 1), repeat=5):
        central = dict((name, nxt) for nxt, name in moves(state, "L"))["S12"]
        assert left_wins(central, "R"), ("central S(1,2) failed", state, central)
        central_checked += 1

    print(
        f"width 5 candidate M5=9: {checked} states checked in "
        f"[9,{max_coordinate}]^5, both turns"
    )
    print(f"central S(1,2) checked on {central_checked} left-turn states")


def check_width5_base_forms(extended):
    form_upper = 25 if extended else 12
    form1_upper = 23 if extended else 12
    forms = [
        ("(a,4,c,d,e)", 8, form_upper, lambda v: (v[0], 4, v[1], v[2], v[3])),
        ("(a,5,c,d,e)", 8, form_upper, lambda v: (v[0], 5, v[1], v[2], v[3])),
        ("(a,1,c,d,e)", 6, form1_upper, lambda v: (v[0], 1, v[1], v[2], v[3])),
    ]
    for label, lower, upper, build in forms:
        count = 0
        for params in product(range(lower, upper + 1), repeat=4):
            state = build(params)
            assert left_wins(state, "R"), (label, state)
            count += 1
        print(f"{label}: {count} right-to-move states checked")

    edge_upper = 30 if extended else 12
    count = 0
    for c, d, e in product(range(9, edge_upper + 1), repeat=3):
        state = (7, 4, c, d, e)
        assert left_wins(state, "R"), ("edge F3", state)
        count += 1
    print(f"edge (7,4,c,d,e): {count} states checked")

    count = 0
    for a, d, e in product(range(9, edge_upper + 1), repeat=3):
        state = (a, 4, 7, d, e)
        assert left_wins(state, "R"), ("edge F4", state)
        count += 1
    print(f"edge (a,4,7,d,e): {count} states checked")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--extended",
        action="store_true",
        help="check larger finite boxes",
    )
    args = parser.parse_args()
    max_coordinate = 20 if args.extended else 12

    check_width2_r0()
    check_width4_barrier()
    check_width5_barrier(max_coordinate)
    check_width5_base_forms(args.extended)
    print("All finite checks passed. This is not an unbounded proof.")


if __name__ == "__main__":
    main()
