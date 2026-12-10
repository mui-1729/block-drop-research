"""Verify the finite S(5,6) branch certificate for the 7x7 game.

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


A = (7, 4, 7, 4, 5, 5, 7)
C = [
    (2, 0, 0, 4, 5, 0, 3),
    (2, 0, 0, 1, 4, 4, 4),
    (2, 0, 0, 4, 1, 4, 4),
    (0, 3, 0, 4, 4, 4, 4),
    (3, 0, 3, 1, 4, 4, 4),
    (1, 1, 0, 4, 5, 5, 4),
    (2, 2, 7, 1, 5, 0, 3),
    (2, 0, 0, 1, 7, 4, 7),
    (3, 0, 2, 2, 7, 1, 7),
    (2, 0, 0, 4, 5, 5, 7),
    (4, 0, 0, 1, 7, 4, 7),
    (3, 0, 3, 1, 7, 4, 7),
    (3, 3, 0, 4, 5, 5, 7),
    (3, 0, 5, 4, 7, 4, 7),
    (7, 0, 3, 3, 5, 5, 7),
    (4, 4, 4, 1, 7, 4, 7),
    (7, 4, 7, 4, 5, 5, 7),
]
N = [(7, 4, 0, 3, 3, 5, 7)]
B = [
    (0, 0, 0, 0, 0, 0, 3),
    (0, 0, 0, 1, 0, 0, 2),
    (1, 0, 0, 0, 0, 0, 2),
    (0, 0, 2, 1, 0, 0, 2),
    (2, 0, 0, 0, 0, 0, 3),
    (2, 0, 0, 1, 0, 0, 2),
    (2, 0, 0, 0, 0, 0, 4),
    (0, 0, 1, 4, 0, 0, 2),
    (0, 0, 2, 1, 0, 0, 4),
    (0, 0, 3, 0, 0, 0, 4),
    (0, 0, 5, 0, 0, 0, 2),
    (2, 0, 0, 1, 0, 0, 4),
    (2, 2, 0, 0, 0, 0, 3),
    (0, 0, 5, 1, 0, 0, 2),
    (1, 0, 0, 0, 0, 0, 7),
    (1, 1, 0, 2, 0, 0, 4),
    (1, 1, 0, 4, 0, 0, 2),
    (0, 0, 2, 0, 0, 0, 7),
    (0, 0, 2, 1, 3, 0, 3),
    (0, 0, 2, 4, 0, 3, 0),
    (0, 3, 0, 2, 0, 0, 4),
    (0, 3, 0, 4, 0, 0, 2),
    (1, 1, 1, 1, 2, 0, 3),
    (2, 0, 0, 1, 3, 0, 3),
    (0, 0, 2, 0, 0, 1, 7),
    (0, 0, 3, 0, 0, 0, 7),
    (1, 1, 3, 1, 0, 0, 4),
    (2, 0, 0, 2, 0, 0, 7),
    (3, 0, 1, 1, 1, 1, 4),
    (0, 3, 0, 3, 1, 1, 4),
    (0, 3, 0, 4, 1, 1, 3),
    (1, 1, 0, 3, 0, 3, 4),
    (1, 1, 0, 4, 0, 3, 3),
    (1, 1, 3, 1, 3, 0, 3),
    (0, 0, 4, 1, 5, 0, 3),
    (1, 1, 0, 4, 0, 3, 4),
    (0, 0, 2, 2, 3, 0, 7),
    (2, 0, 0, 4, 5, 0, 3),
    (2, 0, 0, 3, 0, 3, 7),
    (2, 2, 4, 0, 0, 0, 7),
    (3, 0, 0, 0, 4, 1, 7),
    (3, 3, 0, 2, 0, 0, 7),
    (2, 0, 0, 4, 0, 3, 7),
    (4, 4, 0, 0, 0, 1, 7),
    (2, 2, 2, 3, 0, 1, 7),
    (3, 0, 5, 0, 0, 2, 7),
    (3, 0, 5, 2, 0, 0, 7),
    (3, 0, 5, 4, 0, 3, 3),
    (3, 1, 1, 3, 3, 0, 7),
    (3, 3, 1, 1, 3, 0, 7),
    (7, 0, 0, 2, 2, 0, 7),
    (2, 0, 0, 3, 0, 5, 7),
    (3, 3, 0, 3, 0, 3, 7),
    (4, 0, 0, 0, 7, 1, 7),
    (3, 0, 3, 3, 0, 4, 7),
    (3, 3, 0, 4, 0, 3, 7),
    (4, 4, 1, 1, 3, 0, 7),
    (4, 4, 4, 1, 0, 0, 7),
    (7, 1, 0, 3, 1, 1, 7),
    (3, 0, 5, 3, 0, 3, 7),
    (7, 1, 0, 2, 2, 2, 7),
    (7, 0, 3, 1, 1, 3, 7),
    (7, 1, 0, 1, 1, 5, 7),
    (4, 5, 5, 1, 1, 0, 7),
    (7, 0, 0, 2, 5, 5, 7),
    (7, 0, 0, 2, 7, 4, 7),
    (7, 0, 0, 4, 5, 5, 7),
    (7, 0, 3, 3, 5, 5, 7),
    (7, 0, 3, 3, 7, 4, 7),
    (7, 0, 3, 4, 7, 4, 7),
]
BUDGET = {i: (2 if i in (16, 17) else 1) for i in range(1, 18)}

C_POLICY = {
    1: {"S4-5": ("S4-5", "B5")},
    2: {"S5-6": ("S6-7", "B4"), "S6-7": ("S5-6", "B6"),
        "H4-6": ("V7-7", "B3"), "H5-7": ("V6-6", "B24")},
    3: {"S6-7": ("S6-7", "B8"), "H4-6": ("V7-7", "B3"),
        "H5-7": ("V4-4", "B2")},
    4: {"S4-5": ("S5-6", "B21"), "S5-6": ("S6-7", "B20"),
        "S6-7": ("S5-6", "B22"), "H4-6": ("S5-6", "B30"),
        "H5-7": ("S5-6", "B31")},
    5: {"S5-6": ("S6-7", "B19"), "S6-7": ("S5-6", "B24"),
        "H3-5": ("S6-7", "B13"), "H4-6": ("V1-1", "B10"),
        "H5-7": ("S6-7", "B34")},
    6: {"S4-5": ("S5-6", "B16"), "S5-6": ("V5-5", "B36"),
        "S6-7": ("S5-6", "B17"), "H4-6": ("V5-5", "B32"),
        "H5-7": ("V5-5", "B33")},
    7: {"S1-2": ("V3-3", "B35"), "S2-3": ("V7-7", "B14"),
        "H1-3": ("V5-5", "B23"), "H2-4": ("V7-7", "B11"),
        "H3-5": ("S1-2", "B1")},
    8: {"S5-6": ("S6-7", "B4"), "S6-7": ("S5-6", "B6"),
        "H4-6": ("V7-7", "B7"), "H5-7": ("V6-6", "B24")},
    9: {"S3-4": ("V5-5", "B41"), "S4-5": ("V1-1", "B25"),
        "H3-5": ("V7-7", "B29"), "H4-6": ("V1-1", "B18"),
        "H5-7": ("S3-4", "B1")},
    10: {"S4-5": ("S5-6", "B28"), "S5-6": ("V5-5", "B43"),
         "S6-7": ("V6-6", "C1"), "H4-6": ("V5-5", "B39"),
         "H5-7": ("V5-5", "C3")},
    11: {"S5-6": ("S6-7", "B9"), "S6-7": ("S5-6", "B12"),
         "H4-6": ("V1-1", "B15"), "H5-7": ("S6-7", "B27")},
    12: {"S5-6": ("S6-7", "B19"), "S6-7": ("S5-6", "B24"),
         "H3-5": ("S6-7", "B13"), "H4-6": ("V1-1", "B26"),
         "H5-7": ("S6-7", "B34")},
    13: {"S1-2": ("V7-7", "C6"), "S4-5": ("S5-6", "B42"),
         "S5-6": ("V5-5", "B56"), "S6-7": ("V6-6", "B48"),
         "H4-6": ("V5-5", "B53"), "H5-7": ("V1-1", "C4")},
    14: {"S3-4": ("V6-6", "C9"), "S4-5": ("S5-6", "B47"),
         "S5-6": ("S4-5", "B46"), "S6-7": ("V4-4", "C7"),
         "H3-5": ("V5-5", "B55"), "H4-6": ("V5-5", "B60"),
         "H5-7": ("V5-5", "B48")},
    15: {"S3-4": ("V7-7", "B64"), "S4-5": ("S6-7", "B50"),
         "S5-6": ("S4-5", "B62"), "S6-7": ("S5-6", "B49"),
         "H3-5": ("S5-6", "B51"), "H4-6": ("S6-7", "B37"),
         "H5-7": ("S4-5", "B57")},
    16: {"S1-2": ("S2-3", "C8"), "S2-3": ("S2-3", "C11"),
         "S5-6": ("S5-6", "B58"), "S6-7": ("S5-6", "C2"),
         "H1-3": ("V2-2", "C12"), "H2-4": ("V6-6", "B54"),
         "H3-5": ("V6-6", "B44"), "H4-6": ("S1-2", "B40"),
         "H5-7": ("V6-6", "C5")},
    17: {"S1-2": ("S2-3", "C10"), "S2-3": ("S2-3", "B67"),
         "S3-4": ("S2-3", "B65"), "S4-5": ("S5-6", "B66"),
         "S5-6": ("V6-6", "B70"), "S6-7": ("V6-6", "C14"),
         "H1-3": ("V3-3", "C13"), "H2-4": ("V2-2", "C15"),
         "H3-5": ("V3-3", "N1"), "H4-6": ("V6-6", "B69"),
         "H5-7": ("V4-4", "C16")},
}
N_POLICY = {
    1: {"S1-2": ("V5-5", "B52"), "S4-5": ("V2-2", "B63"),
        "S5-6": ("V2-2", "B59"), "S6-7": ("V6-6", "B55"),
        "H4-6": ("V2-2", "B61"), "H5-7": ("V2-2", "B45")},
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
    assert counts == {"t>q": 56, "no right move": 4, "no S and t>=q": 10}
    return counts


def verify():
    c_map = {x: f"C{i}" for i, x in enumerate(C, 1)}
    n_map = {x: f"N{i}" for i, x in enumerate(N, 1)}
    b_map = {x: f"B{i}" for i, x in enumerate(B, 1)}
    assert len(C) == 17 and len(N) == 1 and len(B) == 70
    assert all(canon(x) == x for x in C + N + B)
    assert BUDGET == {i: (2 if i in (16, 17) else 1) for i in range(1, 18)}

    opening = (7, 4, 7, 7, 7, 7, 7)
    opening_right = legal_moves(opening, "R")
    after_s56 = apply_move(opening_right["S5-6"], "V4-4")
    assert canon(after_s56) == A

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
    assert total_c == 91 and total_n == 6
    return total_c, total_n, base_counts


if __name__ == "__main__":
    c_edges, n_edges, base_counts = verify()
    print("C states=17, N states=1, B states=70")
    print("C right replies=", c_edges, "N right replies=", n_edges, "total=", c_edges + n_edges)
    print("C budgets: 15 states at 1 square, 2 states at 2 squares")
    print("B proof classes:", base_counts)
    print("PASS: finite certificate verified; no 8**7 enumeration performed")
