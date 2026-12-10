"""Verify the finite H(5,6,7) branch certificate for the 7x7 game.

Only the listed C/N/B states are checked. No 8**7 enumeration or dynamic
programming solve is performed.
"""

W = 7


def apply_move(x, name):
    kind = name[0]
    start_s, end_s = name[1:].split("-")
    start, end = int(start_s) - 1, int(end_s)
    k = end - start
    assert k == {"V": 1, "S": 2, "H": 3}[kind]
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


A = (6, 3, 6, 7, 7, 4, 7)
C = [
    (0, 0, 0, 0, 4, 4, 7),
    (1, 0, 0, 0, 4, 4, 7),
    (1, 1, 6, 4, 3, 0, 3),
    (0, 0, 0, 4, 7, 1, 7),
    (0, 0, 7, 4, 6, 1, 1),
    (1, 1, 0, 0, 7, 4, 7),
    (1, 1, 6, 3, 3, 0, 7),
    (2, 2, 0, 0, 7, 4, 7),
    (3, 0, 3, 7, 6, 3, 6),
    (1, 1, 6, 4, 7, 4, 7),
    (2, 2, 7, 7, 6, 0, 6),
    (6, 1, 1, 4, 7, 4, 7),
    (6, 0, 5, 5, 5, 4, 7),
    (6, 0, 6, 5, 5, 4, 7),
    (6, 3, 6, 7, 7, 4, 7),
]
N = [
    (2, 0, 0, 4, 1, 1, 6),
    (3, 0, 3, 4, 1, 1, 6),
    (1, 1, 3, 3, 0, 4, 7),
]
B = [
    (0, 0, 0, 1, 0, 0, 0),
    (0, 0, 0, 0, 0, 0, 2),
    (0, 0, 0, 0, 2, 0, 0),
    (0, 0, 0, 1, 0, 0, 2),
    (0, 0, 2, 0, 0, 0, 1),
    (1, 0, 0, 0, 0, 0, 2),
    (0, 0, 0, 0, 0, 0, 4),
    (0, 0, 2, 0, 0, 1, 1),
    (0, 0, 3, 0, 0, 0, 1),
    (1, 1, 0, 0, 0, 0, 2),
    (0, 0, 0, 1, 1, 0, 3),
    (0, 0, 4, 0, 0, 0, 1),
    (2, 0, 0, 0, 0, 0, 3),
    (0, 0, 0, 0, 3, 0, 3),
    (0, 0, 0, 0, 0, 1, 6),
    (0, 0, 0, 1, 3, 0, 3),
    (1, 0, 0, 0, 3, 0, 3),
    (1, 1, 0, 0, 2, 0, 3),
    (1, 1, 2, 0, 0, 0, 3),
    (0, 0, 0, 0, 0, 1, 7),
    (0, 0, 0, 1, 7, 0, 0),
    (0, 0, 3, 0, 3, 1, 1),
    (1, 0, 0, 0, 0, 0, 7),
    (1, 1, 0, 0, 3, 0, 3),
    (0, 0, 0, 1, 1, 0, 7),
    (0, 0, 3, 0, 0, 0, 6),
    (0, 0, 7, 0, 0, 1, 1),
    (1, 0, 0, 0, 0, 1, 7),
    (1, 1, 0, 3, 0, 2, 2),
    (1, 1, 3, 1, 1, 0, 3),
    (2, 2, 0, 0, 3, 0, 3),
    (3, 0, 1, 1, 1, 1, 3),
    (0, 0, 0, 3, 0, 1, 7),
    (0, 0, 7, 0, 0, 2, 2),
    (1, 1, 0, 0, 2, 0, 7),
    (1, 1, 1, 1, 0, 0, 7),
    (2, 2, 0, 0, 0, 0, 7),
    (2, 2, 0, 0, 0, 1, 6),
    (1, 1, 1, 1, 0, 1, 7),
    (1, 1, 6, 1, 1, 0, 3),
    (3, 0, 1, 1, 1, 1, 6),
    (3, 0, 2, 2, 0, 0, 6),
    (1, 1, 3, 1, 1, 0, 7),
    (2, 1, 1, 1, 3, 0, 6),
    (3, 0, 3, 0, 0, 2, 6),
    (2, 0, 0, 4, 4, 0, 6),
    (1, 1, 6, 2, 0, 0, 7),
    (2, 2, 7, 0, 0, 0, 6),
    (6, 1, 1, 2, 0, 0, 7),
    (0, 0, 2, 5, 5, 0, 6),
    (2, 0, 0, 5, 5, 0, 6),
    (0, 0, 2, 5, 6, 0, 6),
    (1, 1, 1, 7, 3, 0, 6),
    (1, 1, 6, 4, 0, 0, 7),
    (2, 0, 0, 5, 6, 0, 6),
    (3, 3, 1, 1, 5, 0, 6),
    (6, 1, 1, 4, 0, 0, 7),
    (3, 0, 3, 4, 4, 0, 6),
    (3, 3, 1, 1, 6, 0, 6),
    (0, 0, 7, 4, 4, 0, 6),
    (1, 1, 6, 3, 3, 0, 7),
    (6, 1, 1, 3, 3, 0, 7),
    (2, 2, 4, 4, 4, 0, 6),
    (6, 0, 3, 1, 1, 4, 7),
    (6, 0, 5, 1, 1, 3, 7),
    (6, 0, 5, 3, 1, 1, 7),
    (6, 0, 6, 1, 1, 3, 7),
    (6, 0, 6, 3, 1, 1, 7),
    (6, 0, 0, 2, 7, 4, 7),
    (6, 0, 6, 3, 3, 3, 7),
    (6, 3, 6, 7, 0, 0, 7),
    (2, 2, 7, 7, 6, 0, 6),
    (6, 0, 4, 4, 7, 4, 7),
    (6, 0, 5, 5, 5, 4, 7),
    (6, 0, 6, 5, 5, 4, 7),
]
BUDGET = {i: (2 if i in (10, 15) else 1) for i in range(1, 16)}

C_POLICY = {
    1: {"S5-6": ("S6-7", "B3"), "S6-7": ("S5-6", "B2"),
        "H5-7": ("V6-6", "B14")},
    2: {"S5-6": ("S6-7", "B5"), "S6-7": ("S5-6", "B6"),
        "H5-7": ("V6-6", "B17")},
    3: {"S3-4": ("S4-5", "B19"), "S4-5": ("V3-3", "B30"),
        "H1-3": ("S4-5", "B11"), "H2-4": ("V7-7", "B9"),
        "H3-5": ("S3-4", "B18")},
    4: {"S4-5": ("S4-5", "B20"), "H4-6": ("V7-7", "B7"),
        "H5-7": ("V4-4", "B1")},
    5: {"S3-4": ("S4-5", "B8"), "S4-5": ("S4-5", "B27"),
        "H3-5": ("V4-4", "B22"), "H4-6": ("V3-3", "B12"),
        "H5-7": ("V4-4", "B21")},
    6: {"S5-6": ("S6-7", "B8"), "S6-7": ("S5-6", "B10"),
        "H5-7": ("V6-6", "B24")},
    7: {"S3-4": ("V5-5", "B36"), "S4-5": ("V3-3", "B43"),
        "H1-3": ("S4-5", "B25"), "H2-4": ("V5-5", "B23"),
        "H3-5": ("S3-4", "B35")},
    8: {"S1-2": ("V5-5", "C1"), "S5-6": ("S5-6", "B37"),
        "S6-7": ("S6-7", "B34"), "H5-7": ("V6-6", "B31")},
    9: {"S3-4": ("S6-7", "B40"), "S4-5": ("V6-6", "B58"),
        "S5-6": ("S3-4", "B41"), "S6-7": ("S3-4", "B40"),
        "H3-5": ("S5-6", "B42"), "H4-6": ("S4-5", "B45"),
        "H5-7": ("S4-5", "B31")},
    10: {"S3-4": ("S3-4", "C6"), "S4-5": ("S5-6", "B47"),
         "S5-6": ("S5-6", "B54"), "S6-7": ("S6-7", "C5"),
         "H1-3": ("V6-6", "C4"), "H2-4": ("V5-5", "C2"),
         "H3-5": ("V5-5", "N3"), "H4-6": ("V6-6", "C7"),
         "H5-7": ("V6-6", "C3")},
    11: {"S1-2": ("S4-5", "B60"), "S2-3": ("S4-5", "B46"),
         "S3-4": ("S2-3", "B55"), "S4-5": ("S2-3", "B46"),
         "H1-3": ("V5-5", "B53"), "H2-4": ("V5-5", "B44"),
         "H3-5": ("S2-3", "B51")},
    12: {"S4-5": ("S5-6", "B49"), "S5-6": ("S5-6", "B57"),
         "S6-7": ("S5-6", "N1"), "H1-3": ("V6-6", "C4"),
         "H2-4": ("S6-7", "B48"), "H3-5": ("S6-7", "B38"),
         "H4-6": ("V6-6", "B62"), "H5-7": ("V6-6", "N2")},
    13: {"S3-4": ("S4-5", "B64"), "S4-5": ("S5-6", "B66"),
         "S5-6": ("S6-7", "B50"), "S6-7": ("S5-6", "B51"),
         "H3-5": ("S6-7", "B63"), "H4-6": ("S4-5", "B65"),
         "H5-7": ("S4-5", "B56")},
    14: {"S3-4": ("S4-5", "B64"), "S4-5": ("S5-6", "B68"),
         "S5-6": ("S6-7", "B52"), "S6-7": ("S5-6", "B55"),
         "H3-5": ("S6-7", "B63"), "H4-6": ("S4-5", "B67"),
         "H5-7": ("S4-5", "B59")},
    15: {"S1-2": ("V4-4", "C10"), "S2-3": ("V4-4", "C12"),
         "S3-4": ("V2-2", "B73"), "S4-5": ("V2-2", "C14"),
         "S5-6": ("S5-6", "B71"), "S6-7": ("V2-2", "C11"),
         "H1-3": ("S3-4", "C8"), "H2-4": ("S2-3", "B69"),
         "H3-5": ("V2-2", "C13"), "H4-6": ("V2-2", "B70"),
         "H5-7": ("V6-6", "C9")},
}
N_POLICY = {
    1: {"H4-6": ("V7-7", "B13"), "H5-7": ("V4-4", "B4")},
    2: {"S3-4": ("V7-7", "B32"), "H3-5": ("V1-1", "B15"),
        "H4-6": ("V1-1", "B26"), "H5-7": ("V4-4", "B16")},
    3: {"S3-4": ("V6-6", "B39"), "S6-7": ("V3-3", "B29"),
        "H1-3": ("V6-6", "B33"), "H2-4": ("V6-6", "B28")},
}


def verify_base():
    counts = {"t>q": 0, "no right move": 0, "no S and t>=q": 0}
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
            raise AssertionError(("uncertified B", x, protected, t, q, rm))
    assert counts == {"t>q": 61, "no right move": 8, "no S and t>=q": 6}
    return counts


def verify():
    c_map = {x: f"C{i}" for i, x in enumerate(C, 1)}
    n_map = {x: f"N{i}" for i, x in enumerate(N, 1)}
    b_map = {x: f"B{i}" for i, x in enumerate(B, 1)}
    assert len(C) == 15 and len(N) == 3 and len(B) == 75
    assert all(canon(x) == x for x in C + N + B)
    assert {x for x in C if x in set(B)} == {C[6], C[10], C[12], C[13]}
    assert BUDGET == {i: (2 if i in (10, 15) else 1) for i in range(1, 16)}

    opening = (7, 4, 7, 7, 7, 7, 7)
    opening_right = legal_moves(opening, "R")
    after_h = apply_move(opening_right["H5-7"], "V6-6")
    assert canon(after_h) == A

    total_c = total_n = 0
    for i, x in enumerate(C, 1):
        rm = legal_moves(x, "R")
        policy = C_POLICY[i]
        assert set(rm) == set(policy), ("C coverage", i, set(rm), set(policy))
        for right_move, (left_move, target) in policy.items():
            z = apply_move(rm[right_move], left_move)
            assert sum(z) < sum(x)
            cost = 1 if left_move.startswith("S") else 0
            if target.startswith("C"):
                target_id = int(target[1:])
                assert c_map.get(canon(z)) == target
                assert cost + BUDGET[target_id] <= BUDGET[i]
            elif target.startswith("N"):
                assert n_map.get(canon(z)) == target
                assert cost <= BUDGET[i]
            else:
                assert b_map.get(canon(z)) == target
                assert cost <= BUDGET[i]
            total_c += 1

    for i, x in enumerate(N, 1):
        rm = legal_moves(x, "R")
        policy = N_POLICY[i]
        assert set(rm) == set(policy), ("N coverage", i, set(rm), set(policy))
        for right_move, (left_move, target) in policy.items():
            assert left_move.startswith("V")
            z = apply_move(rm[right_move], left_move)
            assert sum(z) < sum(x)
            assert b_map.get(canon(z)) == target
            total_n += 1

    base_counts = verify_base()
    assert total_c == 87 and total_n == 10
    return total_c, total_n, base_counts


if __name__ == "__main__":
    c_edges, n_edges, base_counts = verify()
    print("C states=15, N states=3, B states=75")
    print("C right replies=", c_edges, "N right replies=", n_edges, "total=", c_edges + n_edges)
    print("C budgets: 13 states at 1 square, 2 states at 2 squares")
    print("B proof classes:", base_counts)
    print("PASS: finite certificate verified; no 8**7 enumeration performed")
