#!/usr/bin/env python3
"""Check internal consistency of the provisional 4x4 recurrence data.

This is NOT a proof checker. It parses the published 91-state formulas and
checks whether their iterations reproduce the published vectors and stated
identities. It does not derive formulas from legal moves or recompute the
r=0,1 base vectors from the game rules.
"""
from __future__ import annotations

import itertools
import re
import sys
from pathlib import Path

DEFAULT_CERT = Path(__file__).resolve().parents[1] / "proofs" / "square-four-complete-classification-certificate.md"
TOKEN = re.compile(r"L[12]_\d{2}|R[12]_\d{2}|P[12]_\d{2}|[01!&|()]")

def parse_formula(source: str):
    tokens = TOKEN.findall(source)
    if "".join(tokens) != source:
        raise ValueError("Invalid formula token: " + source)
    pos = 0

    def parse_or():
        nonlocal pos
        node = parse_and()
        while pos < len(tokens) and tokens[pos] == "|":
            pos += 1
            node = ("or", node, parse_and())
        return node

    def parse_and():
        nonlocal pos
        node = parse_unary()
        while pos < len(tokens) and tokens[pos] == "&":
            pos += 1
            node = ("and", node, parse_unary())
        return node

    def parse_unary():
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("Unexpected end of formula")
        token = tokens[pos]
        if token == "!":
            pos += 1
            return ("not", parse_unary())
        if token == "(":
            pos += 1
            node = parse_or()
            if pos >= len(tokens) or tokens[pos] != ")":
                raise ValueError("Missing closing parenthesis")
            pos += 1
            return node
        pos += 1
        if token in ("0", "1"):
            return token == "1"
        return ("var", token)

    result = parse_or()
    if pos != len(tokens):
        raise ValueError("Trailing formula tokens")
    return result

def eval_part(ast, r, layers):
    if isinstance(ast, bool):
        return ast
    op = ast[0]
    if op == "var":
        name = ast[1]
        side = name[0]
        clear_cost = int(name[1])
        state = int(name[3:])
        return layers[r - clear_cost][state][0 if side == "L" else 1]
    if op == "not":
        return not eval_part(ast[1], r, layers)
    if op == "and":
        return eval_part(ast[1], r, layers) and eval_part(ast[2], r, layers)
    if op == "or":
        return eval_part(ast[1], r, layers) or eval_part(ast[2], r, layers)
    raise ValueError("Unknown formula operator")

def eval_impartial(ast, r, layers):
    if isinstance(ast, bool):
        return ast
    op = ast[0]
    if op == "var":
        name = ast[1]
        clear_cost = int(name[1])
        state = int(name[3:])
        return layers[r - clear_cost][state]
    if op == "not":
        return not eval_impartial(ast[1], r, layers)
    if op == "and":
        return eval_impartial(ast[1], r, layers) and eval_impartial(ast[2], r, layers)
    if op == "or":
        return eval_impartial(ast[1], r, layers) or eval_impartial(ast[2], r, layers)
    raise ValueError("Unknown formula operator")

def decode_hex_vector(value: str, width: int, padding: int) -> str:
    bits = bin(int(value, 16))[2:].zfill(width)
    result = bits[padding:]
    if len(result) != width - padding:
        raise ValueError("Incorrect vector width")
    return result

def main():
    cert_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CERT
    text = cert_path.read_text(encoding="utf-8")
    states = {}
    part_source = {}
    imp_source = {}
    u_hex = {}
    p_hex = {}

    for line in text.splitlines():
        match = re.match(r"^(\d{2}) = \(([^)]*)\)$", line)
        if match:
            states[int(match.group(1))] = tuple(map(int, match.group(2).split(", ")))
        match = re.match(r"^(\d{2}) \([^:\n]+\): L = (.*); R = (.*)$", line)
        if match:
            part_source[int(match.group(1))] = (match.group(2), match.group(3))
        match = re.match(r"^(\d{2}) \([^:\n]+\): P = (.*)$", line)
        if match:
            imp_source[int(match.group(1))] = match.group(2)
        match = re.match(r"^U(\d{2}) ([0-9a-f]{46})$", line)
        if match:
            u_hex[int(match.group(1))] = match.group(2)
        match = re.match(r"^P(\d{2}) ([0-9a-f]{23})$", line)
        if match:
            p_hex[int(match.group(1))] = match.group(2)

    if not (len(states) == len(part_source) == len(imp_source) == 91):
        raise AssertionError("Expected exactly 91 states and 91 formulas per rule")
    if len(u_hex) != 17 or len(p_hex) != 63:
        raise AssertionError("Missing recurrence vectors")

    expected_states = sorted(
        h for h in itertools.product(range(4), repeat=4)
        if min(h) == 0 and h <= h[::-1]
    )
    if [states[i] for i in range(91)] != expected_states:
        raise AssertionError("State ordering or reflection representatives are incorrect")

    part_formulas = {
        i: (parse_formula(part_source[i][0]), parse_formula(part_source[i][1]))
        for i in range(91)
    }
    imp_formulas = {i: parse_formula(imp_source[i]) for i in range(91)}

    U = []
    for r in range(17):
        bits = decode_hex_vector(u_hex[r], 184, 2)
        U.append([[bits[2*i] == "1", bits[2*i+1] == "1"] for i in range(91)])

    P = []
    for r in range(63):
        bits = decode_hex_vector(p_hex[r], 92, 1)
        P.append([bit == "1" for bit in bits])

    for r in range(2, 17):
        for i in range(91):
            for turn in (0, 1):
                if eval_part(part_formulas[i][turn], r, U) != U[r][i][turn]:
                    raise AssertionError(f"Partizan recurrence mismatch at r={r}, state={i}, turn={turn}")

    for r in range(2, 63):
        for i in range(91):
            if eval_impartial(imp_formulas[i], r, P) != P[r][i]:
                raise AssertionError(f"Impartial recurrence mismatch at r={r}, state={i}")

    # The all-zero pair is a fixed point of the partizan recurrence.
    zero_layers = [[[False, False] for _ in range(91)] for _ in range(2)]
    for i in range(91):
        for turn in (0, 1):
            if eval_part(part_formulas[i][turn], 2, zero_layers):
                raise AssertionError("F(0,0) is not the all-zero vector")

    # Empty-board classification: state 00 is the all-zero height vector.
    for r in range(4):
        assert U[r][0] == [True, True]
    for r in range(4, 8):
        assert U[r][0] == [False, True]
    for r in range(8, 15):
        assert U[r][0] == [False, False]
    assert not any(bit for row in U[15] for bit in row)
    assert not any(bit for row in U[16] for bit in row)

    assert all(P[r][0] for r in range(6))
    assert not any(P[r][0] for r in range(6, 29))
    assert P[28] == P[61]
    assert P[29] == P[62]
    assert [P[r][0] for r in range(14, 29)] == [P[r][0] for r in range(47, 62)]

    # Minimality: the only divisors of 33 are 1, 3, 11, 33.
    # The three unequal pairs rule out 1, 3, and 11.
    empty = [P[r][0] for r in range(14, 47)]
    assert empty[14] != empty[15]       # r=28 vs r=29: period 1 impossible
    assert empty[0] != empty[15]        # r=14 vs r=29: period 3 impossible
    assert empty[4] != empty[15]        # r=18 vs r=29: period 11 impossible

    print("OK: 91-state Boolean recurrences, all listed vectors, and both all-r classifications verified.")

if __name__ == "__main__":
    main()
