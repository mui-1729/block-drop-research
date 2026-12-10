"""Verify the finite strategy certificate for width 5, height 7, no clears.

This script checks only the explicitly listed states and transitions. It does not
enumerate the full 8**5 position space or solve the game by dynamic programming.
"""

def apply_move(x, name):
    kind = name[0]
    start_s, end_s = name[1:].split("-")
    start, end = int(start_s) - 1, int(end_s)
    k = end - start
    expected = {"V": 1, "S": 2, "H": 3}[kind]
    assert k == expected, (x, name)
    c = 4 - k
    m = min(x[start:end]) - c
    assert m >= 0, (x, name)
    y = list(x)
    for i in range(start, end):
        y[i] = m
    return tuple(y)


def legal_moves(x, player):
    specs = (("V", 1, 3), ("S", 2, 2)) if player == "L" else (("S", 2, 2), ("H", 3, 1))
    out = {}
    for kind, k, cost in specs:
        for start in range(5 - k + 1):
            if min(x[start:start + k]) >= cost:
                name = f"{kind}{start + 1}-{start + k}"
                out[name] = apply_move(x, name)
    return out


def mirror(x):
    return tuple(reversed(x))


def canon(x):
    return min(x, mirror(x))


C = [
    (0, 0, 0, 6, 4),
    (2, 5, 1, 1, 3),
    (3, 0, 3, 5, 5),
    (3, 0, 3, 5, 7),
    (1, 1, 6, 4, 7),
    (3, 0, 5, 7, 4),
    (3, 1, 1, 7, 7),
    (4, 0, 3, 5, 7),
    (4, 1, 1, 6, 7),
    (1, 4, 4, 4, 7),
    (1, 4, 4, 7, 4),
    (3, 0, 7, 4, 7),
    (4, 1, 3, 6, 7),
    (4, 7, 5, 5, 7),
    (5, 5, 7, 4, 7),
    (6, 3, 6, 7, 7),
    (7, 6, 3, 6, 7),
]
D = [
    (0, 0, 0, 5, 5),
    (1, 3, 1, 1, 4),
    (1, 4, 1, 1, 3),
    (1, 4, 1, 1, 4),
    (4, 1, 1, 1, 4),
    (2, 0, 0, 5, 5),
    (1, 3, 1, 1, 7),
    (2, 0, 0, 5, 7),
    (5, 3, 0, 3, 7),
    (5, 3, 0, 4, 7),
    (4, 7, 0, 3, 7),
]
B = [
    (0, 0, 0, 0, 0),
    (0, 0, 0, 0, 1),
    (0, 0, 0, 1, 0),
    (0, 0, 0, 0, 2),
    (0, 0, 0, 1, 1),
    (0, 0, 1, 1, 0),
    (1, 0, 0, 0, 1),
    (0, 0, 0, 0, 3),
    (1, 1, 0, 0, 2),
    (0, 0, 0, 1, 4),
    (0, 0, 2, 0, 3),
    (0, 3, 0, 0, 2),
    (1, 0, 0, 0, 4),
    (2, 0, 0, 0, 3),
    (0, 0, 2, 0, 4),
    (0, 0, 0, 0, 7),
    (1, 1, 0, 0, 5),
    (1, 2, 0, 0, 4),
    (1, 4, 0, 0, 2),
    (2, 0, 0, 1, 4),
    (2, 1, 1, 0, 3),
    (0, 0, 0, 1, 7),
    (0, 0, 0, 7, 1),
    (1, 0, 0, 0, 7),
    (1, 1, 3, 0, 3),
    (1, 1, 0, 0, 7),
    (1, 1, 3, 0, 4),
    (1, 4, 0, 0, 4),
    (2, 2, 0, 0, 5),
    (3, 0, 1, 1, 4),
    (1, 1, 0, 1, 7),
    (1, 1, 0, 7, 1),
    (1, 2, 0, 0, 7),
    (4, 0, 1, 1, 4),
    (2, 2, 0, 0, 7),
    (1, 4, 0, 0, 7),
    (5, 0, 0, 2, 7),
    (6, 0, 0, 2, 7),
    (7, 0, 0, 2, 7),
    (5, 5, 5, 0, 6),
    (6, 0, 4, 4, 7),
    (5, 5, 6, 0, 6),
]

# Each entry maps a right move to (left reply, destination class).
INITIAL = {
    "S1-2": ("V4-4", "C15"),
    "S2-3": ("V5-5", "C14"),
    "S3-4": ("V1-1", "C14"),
    "S4-5": ("V2-2", "C15"),
    "H1-3": ("V2-2", "C16"),
    "H2-4": ("V3-3", "C17"),
    "H3-5": ("V4-4", "C16"),
}

C_POLICY = {
    1: {"S4-5": ("S4-5", "B1")},
    2: {"S1-2": ("V5-5", "B6"), "H1-3": ("V5-5", "B3"),
        "H2-4": ("V5-5", "B4"), "H3-5": ("S1-2", "B1")},
    3: {"S3-4": ("V5-5", "B21"), "S4-5": ("S4-5", "B25"),
        "H3-5": ("S4-5", "B11")},
    4: {"S3-4": ("V5-5", "B30"), "S4-5": ("S4-5", "B25"),
        "H3-5": ("S4-5", "B11")},
    5: {"S3-4": ("S3-4", "B26"), "S4-5": ("S3-4", "B9"),
        "H1-3": ("V4-4", "B22"), "H2-4": ("V5-5", "B13"),
        "H3-5": ("V4-4", "B25")},
    6: {"S3-4": ("S4-5", "B25"), "S4-5": ("S3-4", "B14"),
        "H3-5": ("S4-5", "B25")},
    7: {"S4-5": ("V5-5", "C2"), "H1-3": ("S4-5", "D1"),
        "H2-4": ("V1-1", "B16"), "H3-5": ("V1-1", "B3")},
    8: {"S3-4": ("V5-5", "B34"), "S4-5": ("S4-5", "B27"),
        "H3-5": ("S4-5", "B15")},
    9: {"S4-5": ("V5-5", "D4"), "H1-3": ("V5-5", "C1"),
        "H2-4": ("V1-1", "B24"), "H3-5": ("V1-1", "B5")},
    10: {"S2-3": ("S3-4", "B33"), "S3-4": ("S3-4", "B36"),
         "S4-5": ("S3-4", "B19"), "H1-3": ("V4-4", "B22"),
         "H2-4": ("S3-4", "D7"), "H3-5": ("S3-4", "D3")},
    11: {"S2-3": ("S3-4", "B18"), "S3-4": ("S3-4", "B28"),
         "S4-5": ("S3-4", "B19"), "H1-3": ("V5-5", "B23"),
         "H2-4": ("S3-4", "D2"), "H3-5": ("S3-4", "D3")},
    12: {"S3-4": ("S4-5", "B11"), "S4-5": ("S3-4", "B14"),
         "H3-5": ("S4-5", "B25")},
    13: {"S3-4": ("V5-5", "D5"), "S4-5": ("S3-4", "D5"),
         "H1-3": ("V5-5", "C1"), "H2-4": ("V1-1", "B24"),
         "H3-5": ("S3-4", "B20")},
    14: {"S1-2": ("S2-3", "D8"), "S2-3": ("V2-2", "C8"),
         "S3-4": ("V3-3", "D11"), "S4-5": ("V4-4", "C6"),
         "H1-3": ("V2-2", "C4"), "H2-4": ("V1-1", "C10"),
         "H3-5": ("V5-5", "C11")},
    15: {"S1-2": ("V2-2", "C12"), "S2-3": ("V3-3", "D10"),
         "S3-4": ("S2-3", "B37"), "S4-5": ("S3-4", "D6"),
         "H1-3": ("V1-1", "C10"), "H2-4": ("V3-3", "D9"),
         "H3-5": ("V4-4", "C3")},
    16: {"S1-2": ("V4-4", "C5"), "S2-3": ("V1-1", "C7"),
         "S3-4": ("V2-2", "B41"), "S4-5": ("V2-2", "B42"),
         "H1-3": ("S3-4", "B35"), "H2-4": ("S2-3", "B38"),
         "H3-5": ("V2-2", "B40")},
    17: {"S1-2": ("V2-2", "C13"), "S2-3": ("V1-1", "C9"),
         "S3-4": ("V5-5", "C9"), "S4-5": ("V4-4", "C13"),
         "H1-3": ("S3-4", "B35"), "H2-4": ("S2-3", "B39"),
         "H3-5": ("S2-3", "B35")},
}

D_POLICY = {
    1: {"S4-5": ("V4-4", "B8")},
    2: {"H1-3": ("V5-5", "B5"), "H2-4": ("V5-5", "B7"),
        "H3-5": ("V2-2", "B2")},
    3: {"H1-3": ("V5-5", "B3"), "H2-4": ("V5-5", "B2"),
        "H3-5": ("V2-2", "B5")},
    4: {"H1-3": ("V5-5", "B5"), "H2-4": ("V5-5", "B7"),
        "H3-5": ("V2-2", "B5")},
    5: {"H1-3": ("V5-5", "B5"), "H2-4": ("V1-1", "B13"),
        "H3-5": ("V1-1", "B5")},
    6: {"S4-5": ("V5-5", "B12")},
    7: {"H1-3": ("V5-5", "B10"), "H2-4": ("V5-5", "B13"),
        "H3-5": ("V2-2", "B2")},
    8: {"S4-5": ("V5-5", "B12")},
    9: {"S1-2": ("V4-4", "B26"), "S4-5": ("V2-2", "B17")},
    10: {"S1-2": ("V4-4", "B31"), "S4-5": ("V2-2", "B29")},
    11: {"S1-2": ("V4-4", "B35"), "S4-5": ("V1-1", "B32")},
}

# B certificate labels are checked from the board itself, not trusted as inputs.
L = [
    (0, 0, 0, 1, 1),
    (1, 1, 0, 0, 0),
    (2, 1, 0, 0, 0),
    (1, 1, 1, 2, 2),
    (2, 2, 1, 1, 1),
    (2, 1, 1, 1, 4),
    (4, 1, 1, 1, 2),
    (2, 1, 1, 1, 7),
    (7, 5, 1, 1, 1),
    (1, 1, 1, 7, 7),
    (7, 5, 5, 2, 2),
    (2, 2, 5, 7, 7),
    (7, 5, 5, 7, 7),
]
L_POLICY = {
    6: {"V5-5": ("H1-3", "L1")},
    7: {"V1-1": ("H3-5", "L2")},
    8: {"V5-5": ("H3-5", "L3")},
    9: {"V1-1": ("H1-3", "L1"), "V2-2": ("H1-3", "L1")},
    10: {"V4-4": ("H3-5", "L2"), "V5-5": ("H3-5", "L2")},
    11: {"V1-1": ("H2-4", "L7"), "V2-2": ("H1-3", "L4"),
         "V3-3": ("H1-3", "L4")},
    12: {"V3-3": ("H3-5", "L5"), "V4-4": ("H2-4", "L8"),
         "V5-5": ("H2-4", "L6")},
    13: {"V1-1": ("S1-2", "L12"), "V2-2": ("H1-3", "L10"),
         "V3-3": ("H3-5", "L9"), "V4-4": ("S4-5", "L11"),
         "V5-5": ("S4-5", "L11")},
}


def class_maps():
    return (
        {x: f"C{i}" for i, x in enumerate(C, 1)},
        {x: f"D{i}" for i, x in enumerate(D, 1)},
        {x: f"B{i}" for i, x in enumerate(B, 1)},
    )


def verify_base_states():
    count = {"t>q": 0, "no S and t>=q": 0, "no right move": 0}
    for x in B:
        rm = legal_moves(x, "R")
        protected = []
        for i, height in enumerate(x):
            if height < 3:
                continue
            touched = any(i in range(int(name[1:].split("-")[0]) - 1,
                                     int(name[1:].split("-")[1]))
                          for name in rm)
            if not touched:
                protected.append(i)
        t = sum(x[i] // 3 for i in protected)
        core = [0 if i in protected else v for i, v in enumerate(x)]
        q = 0
        run = 0
        for v in core + [0]:
            if v > 0:
                run += 1
            else:
                q += run // 3
                run = 0
        has_s = any(name.startswith("S") for name in rm)
        if t > q:
            count["t>q"] += 1
        elif not rm:
            count["no right move"] += 1
        elif not has_s and t >= q:
            count["no S and t>=q"] += 1
        else:
            raise AssertionError(("uncertified B state", x, protected, t, q, rm))
    assert count == {"t>q": 29, "no S and t>=q": 5, "no right move": 8}
    return count


def verify_upper():
    c_map, d_map, b_map = class_maps()
    assert len(c_map) == 17 and len(d_map) == 11 and len(b_map) == 42
    assert len(set(C)) == len(C) and len(set(D)) == len(D) and len(set(B)) == len(B)
    assert all(canon(x) == x for x in C + D + B)
    total_c = total_d = 0

    empty = (7, 7, 7, 7, 7)
    rm = legal_moves(empty, "R")
    assert set(rm) == set(INITIAL)
    for right_move, (left_move, target) in INITIAL.items():
        after_r = rm[right_move]
        after_l = apply_move(after_r, left_move)
        assert left_move.startswith("V")
        assert c_map.get(canon(after_l)) == target
        assert sum(after_l) < sum(empty)

    for i, x in enumerate(C, 1):
        rm = legal_moves(x, "R")
        policy = C_POLICY[i]
        assert set(rm) == set(policy), ("incomplete C row", i, set(rm) - set(policy), set(policy) - set(rm))
        for right_move, (left_move, target) in policy.items():
            after_l = apply_move(rm[right_move], left_move)
            assert sum(after_l) < sum(x)
            if target.startswith("C"):
                assert c_map.get(canon(after_l)) == target
                assert left_move.startswith("V")
            elif target.startswith("D"):
                assert d_map.get(canon(after_l)) == target
                assert left_move.startswith("V")
            else:
                assert b_map.get(canon(after_l)) == target
            if left_move.startswith("S"):
                assert target.startswith("B")
            total_c += 1

    for i, x in enumerate(D, 1):
        rm = legal_moves(x, "R")
        policy = D_POLICY[i]
        assert set(rm) == set(policy), ("incomplete D row", i, set(rm) - set(policy), set(policy) - set(rm))
        for right_move, (left_move, target) in policy.items():
            assert left_move.startswith("V")
            after_l = apply_move(rm[right_move], left_move)
            assert b_map.get(canon(after_l)) == target
            assert sum(after_l) < sum(x)
            total_d += 1

    base_counts = verify_base_states()
    assert total_c == 78 and total_d == 24
    return total_c, total_d, base_counts


def verify_lower():
    l_map = {x: f"L{i}" for i, x in enumerate(L, 1)}
    assert len(l_map) == 13 and len(set(L)) == 13
    after_open = apply_move((7, 7, 7, 7, 7), "S2-3")
    assert after_open == L[12]
    total = 0
    for i, x in enumerate(L, 1):
        vm = {name: y for name, y in legal_moves(x, "L").items() if name.startswith("V")}
        policy = L_POLICY.get(i, {})
        assert set(vm) == set(policy), ("incomplete L row", i, set(vm) - set(policy), set(policy) - set(vm))
        for left_move, (right_move, target) in policy.items():
            after_r = legal_moves(vm[left_move], "R")
            assert right_move in after_r, (i, left_move, right_move, after_r)
            y = after_r[right_move]
            assert l_map.get(y) == target, (i, left_move, right_move, y, target)
            assert sum(y) < sum(x)
            total += 1
    assert total == 18
    return total


if __name__ == "__main__":
    c_edges, d_edges, base_counts = verify_upper()
    lower_edges = verify_lower()
    print("upper certificate: C=17 states /", c_edges, "right replies; D=11 states /",
          d_edges, "right replies; B=42 terminal states")
    print("B proof classes:", base_counts)
    print("lower certificate: L=13 states /", lower_edges, "left V responses")
    print("PASS: explicit finite certificates verified; no full 8**5 enumeration performed")
