"""Verify the finite H(1,2,3) branch certificate for the 7x7 game.

Only the 54 explicitly listed states are checked. No 8**7 state-space search
or dynamic-programming solve is performed.
"""

W = 7


def apply_move(x, name):
    kind = name[0]
    start_s, end_s = name[1:].split("-")
    start, end = int(start_s) - 1, int(end_s)
    k = end - start
    expected = {"V": 1, "S": 2, "H": 3}[kind]
    assert k == expected, (x, name)
    reduction = 4 - k
    low = min(x[start:end]) - reduction
    assert low >= 0, (x, name)
    y = list(x)
    for i in range(start, end):
        y[i] = low
    return tuple(y)


def legal_moves(x, player):
    specs = (("V", 1, 3), ("S", 2, 2)) if player == "L" else (("S", 2, 2), ("H", 3, 1))
    out = {}
    for kind, k, threshold in specs:
        for start in range(W - k + 1):
            if min(x[start:start + k]) >= threshold:
                name = f"{kind}{start + 1}-{start + k}"
                out[name] = apply_move(x, name)
    return out


def canon(x):
    return min(x, tuple(reversed(x)))


X0 = (3, 3, 0, 7, 7, 7, 7)
M = [
    (1, 1, 0, 7, 4, 7, 7),
    (3, 3, 0, 5, 2, 7, 7),
    (3, 3, 0, 7, 2, 5, 7),
    (3, 3, 0, 7, 7, 2, 5),
    (3, 3, 0, 6, 3, 6, 7),
    (3, 3, 0, 7, 3, 6, 6),
]
N = [
    (1, 1, 0, 3, 1, 1, 4),
    (1, 1, 0, 4, 1, 1, 4),
    (3, 3, 0, 0, 0, 3, 3),
    (1, 1, 0, 0, 0, 5, 7),
    (0, 0, 4, 7, 0, 3, 3),
    (0, 3, 0, 1, 1, 6, 6),
    (1, 1, 0, 6, 1, 1, 7),
    (1, 1, 0, 7, 1, 1, 6),
    (0, 3, 0, 1, 1, 6, 7),
    (3, 3, 0, 6, 1, 1, 4),
    (3, 3, 0, 7, 1, 1, 4),
    (1, 1, 0, 7, 1, 5, 5),
]
B = [
    (0, 0, 0, 1, 0, 0, 0),
    (0, 0, 0, 0, 0, 1, 1),
    (0, 0, 0, 1, 0, 1, 1),
    (1, 0, 0, 0, 0, 1, 1),
    (1, 1, 0, 0, 0, 0, 2),
    (0, 0, 0, 3, 0, 1, 1),
    (0, 3, 0, 0, 0, 1, 1),
    (1, 1, 0, 0, 0, 0, 3),
    (0, 0, 0, 0, 0, 0, 6),
    (0, 0, 0, 4, 0, 1, 1),
    (1, 1, 0, 0, 0, 0, 4),
    (0, 0, 0, 0, 0, 0, 7),
    (0, 0, 2, 2, 0, 0, 3),
    (0, 3, 0, 0, 0, 0, 4),
    (0, 0, 0, 3, 0, 3, 3),
    (0, 0, 0, 4, 0, 3, 3),
    (0, 0, 1, 7, 0, 1, 1),
    (0, 3, 0, 1, 1, 1, 4),
    (0, 3, 0, 1, 1, 1, 5),
    (0, 3, 0, 5, 1, 1, 1),
    (1, 1, 0, 2, 0, 0, 7),
    (0, 3, 0, 1, 1, 1, 7),
    (0, 3, 0, 7, 1, 1, 1),
    (1, 1, 0, 7, 1, 0, 3),
    (1, 1, 0, 5, 0, 0, 7),
    (1, 1, 0, 7, 0, 0, 5),
    (2, 0, 0, 6, 0, 3, 3),
    (3, 3, 0, 2, 0, 0, 6),
    (1, 1, 0, 3, 0, 3, 7),
    (1, 1, 0, 7, 0, 3, 3),
    (2, 0, 0, 7, 0, 3, 3),
    (3, 3, 0, 2, 0, 0, 7),
    (1, 1, 0, 7, 0, 0, 7),
    (3, 3, 0, 5, 0, 0, 5),
    (0, 3, 0, 0, 0, 7, 7),
]

X0_POLICY = {
    "S1-2": ("V5-5", "M1"),
    "S4-5": ("V5-5", "M2"),
    "S5-6": ("V5-5", "M3"),
    "S6-7": ("V6-6", "M4"),
    "H4-6": ("V5-5", "M5"),
    "H5-7": ("V5-5", "M6"),
}

M_POLICY = {
    1: {"S4-5": ("S5-6", "B21"), "S5-6": ("S5-6", "B33"),
        "S6-7": ("V5-5", "N12"), "H4-6": ("V5-5", "B29"),
        "H5-7": ("V5-5", "B30")},
    2: {"S1-2": ("S5-6", "B25"), "S4-5": ("V1-1", "B35"),
        "S5-6": ("S1-2", "B25"), "S6-7": ("S5-6", "B34"),
        "H4-6": ("V1-1", "B22"), "H5-7": ("V1-1", "B20")},
    3: {"S1-2": ("S4-5", "N4"), "S4-5": ("S6-7", "N3"),
        "S5-6": ("S1-2", "B33"), "S6-7": ("S4-5", "N3"),
        "H4-6": ("V1-1", "B22"), "H5-7": ("V1-1", "B23")},
    4: {"S1-2": ("S5-6", "B26"), "S4-5": ("S5-6", "B34"),
        "S5-6": ("S1-2", "B26"), "S6-7": ("V5-5", "N5"),
        "H4-6": ("V1-1", "B19"), "H5-7": ("V1-1", "B23")},
    5: {"S1-2": ("S5-6", "N7"), "S4-5": ("V1-1", "N9"),
        "S5-6": ("S1-2", "N7"), "S6-7": ("S5-6", "N10"),
        "H4-6": ("S5-6", "B32"), "H5-7": ("S5-6", "B27")},
    6: {"S1-2": ("S5-6", "N8"), "S4-5": ("V1-1", "N6"),
        "S5-6": ("S1-2", "N8"), "S6-7": ("S5-6", "N11"),
        "H4-6": ("S5-6", "B28"), "H5-7": ("S5-6", "B31")},
}

N_POLICY = {
    1: {"H4-6": ("V7-7", "B4"), "H5-7": ("V4-4", "B2")},
    2: {"H4-6": ("V7-7", "B4"), "H5-7": ("V4-4", "B3")},
    3: {"S1-2": ("V7-7", "B7"), "S6-7": ("V1-1", "B7")},
    4: {"S6-7": ("V7-7", "B7")},
    5: {"S3-4": ("V6-6", "B13"), "S6-7": ("V3-3", "B17")},
    6: {"S6-7": ("V6-6", "B18"), "H4-6": ("V2-2", "B9"),
        "H5-7": ("V2-2", "B1")},
    7: {"H4-6": ("V7-7", "B11"), "H5-7": ("V4-4", "B6")},
    8: {"H4-6": ("V7-7", "B8"), "H5-7": ("V4-4", "B10")},
    9: {"S6-7": ("V6-6", "B18"), "H4-6": ("V2-2", "B12"),
        "H5-7": ("V2-2", "B1")},
    10: {"S1-2": ("V4-4", "N1"), "H4-6": ("V1-1", "B14"),
         "H5-7": ("V4-4", "B15")},
    11: {"S1-2": ("V4-4", "N2"), "H4-6": ("V1-1", "B14"),
         "H5-7": ("V4-4", "B16")},
    12: {"S6-7": ("V6-6", "B24"), "H4-6": ("V7-7", "B5"),
         "H5-7": ("V4-4", "B10")},
}


def maps():
    return (
        {x: f"M{i}" for i, x in enumerate(M, 1)},
        {x: f"N{i}" for i, x in enumerate(N, 1)},
        {x: f"B{i}" for i, x in enumerate(B, 1)},
    )


def verify_base():
    counts = {"no right move": 0, "t>q": 0, "no S and t>=q": 0}
    for x in B:
        rm = legal_moves(x, "R")
        protected = []
        for i, height in enumerate(x):
            if height < 3:
                continue
            touched = False
            for name in rm:
                start = int(name[1:].split("-")[0]) - 1
                end = int(name[1:].split("-")[1])
                if start <= i < end:
                    touched = True
                    break
            if not touched:
                protected.append(i)
        t = sum(x[i] // 3 for i in protected)
        core = [0 if i in protected else v for i, v in enumerate(x)]
        q = run = 0
        for v in core + [0]:
            if v > 0:
                run += 1
            else:
                q += run // 3
                run = 0
        has_s = any(name.startswith("S") for name in rm)
        if t > q:
            counts["t>q"] += 1
        elif not rm:
            counts["no right move"] += 1
        elif not has_s and t >= q:
            counts["no S and t>=q"] += 1
        else:
            raise AssertionError(("uncertified base", x, protected, t, q, rm))
    assert counts == {"no right move": 5, "t>q": 25, "no S and t>=q": 5}
    return counts


def verify():
    # Verify the branch entrance: Right H(1,2,3), then Left V(3), reaches X0.
    opening = (7, 4, 7, 7, 7, 7, 7)
    opening_right = legal_moves(opening, "R")
    assert "H1-3" in opening_right
    after_left = apply_move(opening_right["H1-3"], "V3-3")
    assert after_left == X0

    m_map, n_map, b_map = maps()
    assert len(M) == 6 and len(N) == 12 and len(B) == 35
    assert all(canon(x) == x for x in [X0] + M + N + B)
    total_x = total_m = total_n = 0

    x0_moves = legal_moves(X0, "R")
    assert set(x0_moves) == set(X0_POLICY)
    for rm, (lm, target) in X0_POLICY.items():
        z = apply_move(x0_moves[rm], lm)
        assert m_map.get(canon(z)) == target
        assert lm.startswith("V") and sum(z) < sum(X0)
        total_x += 1

    for i, x in enumerate(M, 1):
        rm = legal_moves(x, "R")
        policy = M_POLICY[i]
        assert set(rm) == set(policy), ("M coverage", i, set(rm), set(policy))
        for right_move, (left_move, target) in policy.items():
            z = apply_move(rm[right_move], left_move)
            assert sum(z) < sum(x)
            if target.startswith("N"):
                assert n_map.get(canon(z)) == target
            else:
                assert b_map.get(canon(z)) == target
            total_m += 1

    for i, x in enumerate(N, 1):
        rm = legal_moves(x, "R")
        policy = N_POLICY[i]
        assert set(rm) == set(policy), ("N coverage", i, set(rm), set(policy))
        for right_move, (left_move, target) in policy.items():
            assert left_move.startswith("V")
            z = apply_move(rm[right_move], left_move)
            assert sum(z) < sum(x)
            if target.startswith("N"):
                assert n_map.get(canon(z)) == target
            else:
                assert b_map.get(canon(z)) == target
            total_n += 1

    base_counts = verify_base()
    assert total_x == 6 and total_m == 35 and total_n == 28
    return total_x, total_m, total_n, base_counts


if __name__ == "__main__":
    x_edges, m_edges, n_edges, base_counts = verify()
    print("X0->M:", x_edges, "responses")
    print("M->N/B:", m_edges, "responses")
    print("N->N/B:", n_edges, "responses")
    print("M states=6, N states=12, B states=35")
    print("B proof classes:", base_counts)
    print("PASS: 54-state finite certificate checked; no 8**7 enumeration")
