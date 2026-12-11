#!/usr/bin/env python3
"""Rule-derived finite-state recurrence certificate for the 4x4 block-drop game.

Unlike the exploratory full-position solver, this program derives the recurrence
formulas directly from the legal move rules.  It then recomputes the r=0,1
base layers from height-vector and occupancy-mask recursions, evaluates the generated recurrences, and
checks the published finite vectors and periodicity identities.

Only Python's standard library is used.
"""
from __future__ import annotations

from functools import lru_cache
from itertools import product
from pathlib import Path
import hashlib
import re
import sys

N = 4
ROWS = [sum(1 << (y * N + x) for x in range(N)) for y in range(N)]
COLS = [sum(1 << (y * N + x) for y in range(N)) for x in range(N)]
LINES = ROWS + COLS

# The 91 reflection representatives of compact stable boards.
STATES = sorted(
    h for h in product(range(4), repeat=4)
    if min(h) == 0 and h <= h[::-1]
)
STATE_INDEX = {h: i for i, h in enumerate(STATES)}


def heights_of(board: int) -> tuple[int, ...]:
    """Top occupied level + 1 in each column; works even with holes."""
    out = []
    for x in range(N):
        h = 0
        for y in range(N):
            if board & (1 << (y * N + x)):
                h = y + 1
        out.append(h)
    return tuple(out)


def board_of_compact_heights(hs: tuple[int, ...]) -> int:
    """Build bottom-compacted columns of the given heights."""
    board = 0
    for x, h in enumerate(hs):
        for y in range(h):
            board |= 1 << (y * N + x)
    return board


def shapes(turn: int, impartial: bool):
    # turn 0 = Left, turn 1 = Right
    if impartial:
        return ((1, 3), (2, 2), (3, 1))
    return ((1, 3), (2, 2)) if turn == 0 else ((2, 2), (3, 1))


def legal_height_moves(hs: tuple[int, ...], turn: int, impartial: bool):
    """Moves represented by (width, height, start, resulting top heights)."""
    out = []
    for width, height in shapes(turn, impartial):
        for start in range(N - width + 1):
            landing = max(hs[start:start + width])
            if landing + height > N:
                continue
            nxt = list(hs)
            for x in range(start, start + width):
                nxt[x] = landing + height
            out.append((width, height, start, tuple(nxt)))
    return out


def add_block(board: int, width: int, height: int, start: int) -> int:
    hs = heights_of(board)
    landing = max(hs[start:start + width])
    if landing + height > N:
        raise ValueError("illegal block placement")
    out = board
    for y in range(landing, landing + height):
        for x in range(start, start + width):
            out |= 1 << (y * N + x)
    return out


def clear_once(board: int) -> tuple[int, bool]:
    """Delete all currently full rows/columns simultaneously, then compact."""
    removed = 0
    for line in LINES:
        if board & line == line:
            removed |= line
    if not removed:
        return board, False
    survivors = board & ~removed
    counts = [(survivors & col).bit_count() for col in COLS]
    return board_of_compact_heights(tuple(counts)), True


def clear_chain(board: int) -> tuple[int, int]:
    """Apply all available clear rounds.  The 4x4 lemma proves there are <=2."""
    count = 0
    while True:
        nxt, did_clear = clear_once(board)
        if not did_clear:
            return board, count
        board = nxt
        count += 1
        if count > 2:
            raise AssertionError("the 4x4 two-clear lemma was violated")


def state_after_clear(board: int) -> int:
    """Identify a fully cleared compact stable board modulo reflection."""
    hs = heights_of(board)
    if any(board & line == line for line in LINES):
        raise AssertionError("clear chain did not end in a stable board")
    if min(hs) != 0 or max(hs) > 3:
        raise AssertionError(f"post-clear board is not canonical: {hs}")
    representative = min(hs, hs[::-1])
    return STATE_INDEX[representative]


# ---------- Exact base layers r=0 and r=1, recomputed from the rules ----------

@lru_cache(None)
def no_clear_part(hs: tuple[int, ...], turn: int) -> bool:
    """True iff Left wins; r=0.  Top heights suffice when no more clears exist."""
    moves = legal_height_moves(hs, turn, False)
    if not moves:
        return turn == 1
    values = [no_clear_part(nxt, 1 - turn) for _, _, _, nxt in moves]
    return any(values) if turn == 0 else all(values)


@lru_cache(None)
def no_clear_impartial(hs: tuple[int, ...]) -> bool:
    """True iff the player to move wins; r=0."""
    moves = legal_height_moves(hs, 0, True)
    if not moves:
        return False
    return any(not no_clear_impartial(nxt) for _, _, _, nxt in moves)


@lru_cache(None)
def one_clear_part(board: int, turn: int) -> bool:
    """True iff Left wins; r=1.  At most the first simultaneous clear is made."""
    hs = heights_of(board)
    moves = legal_height_moves(hs, turn, False)
    if not moves:
        return turn == 1
    values = []
    for width, height, start, _ in moves:
        after_move = add_block(board, width, height, start)
        after_clear, did_clear = clear_once(after_move)
        if did_clear:
            # The budget is now 0.  Any newly completed line is intentionally
            # left in place; no-clear play depends only on top heights.
            values.append(no_clear_part(heights_of(after_clear), 1 - turn))
        else:
            values.append(one_clear_part(after_move, 1 - turn))
    return any(values) if turn == 0 else all(values)


@lru_cache(None)
def one_clear_impartial(board: int) -> bool:
    """True iff the player to move wins; r=1."""
    hs = heights_of(board)
    moves = legal_height_moves(hs, 0, True)
    if not moves:
        return False
    values = []
    for width, height, start, _ in moves:
        after_move = add_block(board, width, height, start)
        after_clear, did_clear = clear_once(after_move)
        if did_clear:
            values.append(no_clear_impartial(heights_of(after_clear)))
        else:
            values.append(one_clear_impartial(after_move))
    return any(not value for value in values)


U = [
    [
        (no_clear_part(hs, 0), no_clear_part(hs, 1))
        for hs in STATES
    ],
    [
        (
            one_clear_part(board_of_compact_heights(hs), 0),
            one_clear_part(board_of_compact_heights(hs), 1),
        )
        for hs in STATES
    ],
]
P = [
    [no_clear_impartial(hs) for hs in STATES],
    [one_clear_impartial(board_of_compact_heights(hs)) for hs in STATES],
]


# ---------- Generate the fixed Boolean recurrence from literal move rules ----------

# Expressions are bool constants, ('v', clear_cost, state_index, next_turn)
# variables, ('not', expr), ('and', children), or ('or', children).


def negate(expr):
    if isinstance(expr, bool):
        return not expr
    op = expr[0]
    if op == "not":
        return expr[1]
    if op == "and":
        return make_or(tuple(negate(x) for x in expr[1]))
    if op == "or":
        return make_and(tuple(negate(x) for x in expr[1]))
    return ("not", expr)


def flatten(op, children):
    flat = []
    for child in children:
        if isinstance(child, tuple) and child and child[0] == op:
            flat.extend(child[1])
        else:
            flat.append(child)
    return flat


def make_or(children):
    items = flatten("or", children)
    if any(x is True for x in items):
        return True
    items = [x for x in items if x is not False]
    unique = set(items)
    if any(negate(x) in unique for x in unique):
        return True
    direct = {x for x in unique if not (isinstance(x, tuple) and x and x[0] == "and")}
    kept = []
    for x in unique:
        if isinstance(x, tuple) and x and x[0] == "and" and any(y in direct for y in x[1]):
            continue
        kept.append(x)
    if not kept:
        return False
    if len(kept) == 1:
        return kept[0]
    return ("or", tuple(sorted(kept, key=repr)))


def make_and(children):
    items = flatten("and", children)
    if any(x is False for x in items):
        return False
    items = [x for x in items if x is not True]
    unique = set(items)
    if any(negate(x) in unique for x in unique):
        return False
    direct = {x for x in unique if not (isinstance(x, tuple) and x and x[0] == "or")}
    kept = []
    for x in unique:
        if isinstance(x, tuple) and x and x[0] == "or" and any(y in direct for y in x[1]):
            continue
        kept.append(x)
    if not kept:
        return True
    if len(kept) == 1:
        return kept[0]
    return ("and", tuple(sorted(kept, key=repr)))


def variable(clear_cost: int, state: int, next_turn: int | None):
    return ("v", clear_cost, state, next_turn)


@lru_cache(None)
def derive_part_formula(board: int, turn: int):
    """Expand all no-clear moves until the first clear or a terminal."""
    hs = heights_of(board)
    children = []
    for width, height, start, _ in legal_height_moves(hs, turn, False):
        after_move = add_block(board, width, height, start)
        after_clear, clear_count = clear_chain(after_move)
        if clear_count == 0:
            child = derive_part_formula(after_move, 1 - turn)
        else:
            child = variable(clear_count, state_after_clear(after_clear), 1 - turn)
        children.append(child)
    if not children:
        return turn == 1
    return make_or(children) if turn == 0 else make_and(children)


@lru_cache(None)
def derive_impartial_formula(board: int):
    """P-position recurrence: a move wins iff its child is not P."""
    hs = heights_of(board)
    children = []
    for width, height, start, _ in legal_height_moves(hs, 0, True):
        after_move = add_block(board, width, height, start)
        after_clear, clear_count = clear_chain(after_move)
        if clear_count == 0:
            child = derive_impartial_formula(after_move)
        else:
            child = variable(clear_count, state_after_clear(after_clear), None)
        children.append(negate(child))
    if not children:
        return False
    return make_or(children)


PART_FORMULAS = []
IMPARTIAL_FORMULAS = []
for hs in STATES:
    board = board_of_compact_heights(hs)
    PART_FORMULAS.append((
        derive_part_formula(board, 0),
        derive_part_formula(board, 1),
    ))
    IMPARTIAL_FORMULAS.append(derive_impartial_formula(board))


def evaluate(expr, r: int, part_layers, imp_layers=None, impartial=False):
    if isinstance(expr, bool):
        return expr
    op = expr[0]
    if op == "v":
        clear_cost, state, next_turn = expr[1:]
        if impartial:
            return imp_layers[r - clear_cost][state]
        return part_layers[r - clear_cost][state][next_turn]
    if op == "not":
        return not evaluate(expr[1], r, part_layers, imp_layers, impartial)
    if op == "or":
        return any(evaluate(x, r, part_layers, imp_layers, impartial) for x in expr[1])
    if op == "and":
        return all(evaluate(x, r, part_layers, imp_layers, impartial) for x in expr[1])
    raise ValueError(f"unknown expression operator: {op}")


def decode_hex(value: str, width: int, padding: int) -> str:
    bits = bin(int(value, 16))[2:].zfill(width)
    if len(bits) != width:
        raise AssertionError("hex vector exceeds its declared width")
    result = bits[padding:]
    if len(result) != width - padding:
        raise AssertionError("incorrect padding")
    return result


def read_published_vectors(path: Path):
    text = path.read_text(encoding="utf-8")
    u_hex = {}
    p_hex = {}
    for line in text.splitlines():
        m = re.match(r"^U(\d{2}) ([0-9a-f]{46})$", line)
        if m:
            u_hex[int(m.group(1))] = m.group(2)
        m = re.match(r"^P(\d{2}) ([0-9a-f]{23})$", line)
        if m:
            p_hex[int(m.group(1))] = m.group(2)
    if sorted(u_hex) != list(range(17)):
        raise AssertionError("published U00..U16 vectors are incomplete")
    if sorted(p_hex) != list(range(63)):
        raise AssertionError("published P00..P62 vectors are incomplete")
    return u_hex, p_hex


def formula_digest(formulas) -> str:
    serial = repr(formulas).encode("utf-8")
    return hashlib.sha256(serial).hexdigest()


def main():
    cert_path = (
        Path(sys.argv[1]) if len(sys.argv) > 1
        else Path(__file__).resolve().parents[1] / "proofs" /
             "square-four-complete-classification-certificate.md"
    )
    if len(STATES) != 91:
        raise AssertionError("incorrect stable-state count")

    # Independently recompute all four base vectors from occupancy masks.
    u_hex, p_hex = read_published_vectors(cert_path)
    u0 = decode_hex(u_hex[0], 184, 2)
    u1 = decode_hex(u_hex[1], 184, 2)
    p0 = decode_hex(p_hex[0], 92, 1)
    p1 = decode_hex(p_hex[1], 92, 1)
    computed_u0 = "".join("1" if b else "0" for pair in U[0] for b in pair)
    computed_u1 = "".join("1" if b else "0" for pair in U[1] for b in pair)
    computed_p0 = "".join("1" if b else "0" for b in P[0])
    computed_p1 = "".join("1" if b else "0" for b in P[1])
    assert (computed_u0, computed_u1, computed_p0, computed_p1) == (u0, u1, p0, p1)

    # Generate and evaluate the exact two-layer recurrence from the legal moves.
    for r in range(2, 17):
        U.append([
            tuple(evaluate(PART_FORMULAS[i][turn], r, U) for turn in (0, 1))
            for i in range(91)
        ])
    for r in range(2, 63):
        P.append([
            evaluate(IMPARTIAL_FORMULAS[i], r, U, P, impartial=True)
            for i in range(91)
        ])

    # Every published recurrence vector is reproduced exactly.
    for r in range(17):
        bits = decode_hex(u_hex[r], 184, 2)
        computed = "".join("1" if b else "0" for pair in U[r] for b in pair)
        assert computed == bits, f"U{r:02d} mismatch"
    for r in range(63):
        bits = decode_hex(p_hex[r], 92, 1)
        computed = "".join("1" if b else "0" for b in P[r])
        assert computed == bits, f"P{r:02d} mismatch"

    # Partizan tail: U15=U16=0 and F(0,0)=0.
    assert all(not left and not right for left, right in U[15])
    assert all(not left and not right for left, right in U[16])
    zero_pair = [[(False, False) for _ in STATES] for _ in range(2)]
    assert all(
        not evaluate(PART_FORMULAS[i][turn], 2, zero_pair)
        for i in range(91) for turn in (0, 1)
    )

    # Impartial tail: equality of two consecutive full vectors propagates.
    assert P[28] == P[61]
    assert P[29] == P[62]
    assert [P[r][0] for r in range(14, 29)] == [P[r][0] for r in range(47, 62)]

    # Empty-board outcome classifications.
    def classify(left_first: bool, right_first: bool) -> str:
        if left_first and right_first:
            return "L"
        if not left_first and not right_first:
            return "R"
        if left_first and not right_first:
            return "N"
        return "P"

    part_classes = [classify(*layer[0]) for layer in U]
    assert part_classes[:4] == ["L"] * 4
    assert part_classes[4:8] == ["P"] * 4
    assert part_classes[8:15] == ["R"] * 7
    assert part_classes[8:17] == ["R"] * 9

    impartial_classes = ["N" if layer[0] else "P" for layer in P]
    assert impartial_classes[:6] == ["N"] * 6
    assert impartial_classes[6:29] == ["P"] * 23
    expected_p = set(range(14, 29)) | {32} | set(range(36, 40))
    expected_n = set(range(29, 32)) | set(range(33, 36)) | set(range(40, 47))
    assert {r for r in range(14, 47) if impartial_classes[r] == "P"} == expected_p
    assert {r for r in range(14, 47) if impartial_classes[r] == "N"} == expected_n
    assert all(impartial_classes[r] == impartial_classes[r + 33] for r in range(14, 29))

    # Minimality of the empty-board period 33: all proper divisors are excluded.
    assert impartial_classes[28] != impartial_classes[29]  # excludes period 1
    assert impartial_classes[14] != impartial_classes[29]  # excludes period 3
    assert impartial_classes[18] != impartial_classes[29]  # excludes period 11

    print("PASS: 91 compact stable states; both turn modes.")
    print("PASS: U0,P0 recomputed by no-clear height recursion; U1,P1 recomputed by occupancy-mask recursion.")
    print("PASS: rule-derived formulas reproduce all published U00..U16 and P00..P62 vectors.")
    print("PASS: non-impartial classification: L (r=0..3), P (r=4..7), R (r>=8).")
    print("PASS: impartial classification: N (r=0..5), P (r=6..28), period 33 from r>=14.")
    print("Formula SHA256 (partizan):", formula_digest(PART_FORMULAS))
    print("Formula SHA256 (impartial):", formula_digest(IMPARTIAL_FORMULAS))
    print("Episode states visited (partizan, impartial):",
          derive_part_formula.cache_info().currsize,
          derive_impartial_formula.cache_info().currsize)
    print("Base recursion cache sizes:",
          no_clear_part.cache_info().currsize,
          one_clear_part.cache_info().currsize,
          no_clear_impartial.cache_info().currsize,
          one_clear_impartial.cache_info().currsize)


if __name__ == "__main__":
    main()
