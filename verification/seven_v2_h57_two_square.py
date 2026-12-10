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
    (2, 0, 0, 0, 0, 3, 6),
    (2, 0, 0, 0, 0, 5, 7),
    (2, 0, 0, 0, 3, 1, 7),
    (2, 0, 0, 3, 0, 5, 7),
    (2, 0, 0, 4, 1, 4, 7),
    (2, 0, 0, 4, 3, 0, 7),
    (2, 0, 0, 4, 3, 4, 7),
    (3, 0, 3, 0, 0, 3, 6),
    (3, 0, 3, 0, 0, 5, 7),
    (4, 4, 4, 1, 4, 3, 6),
    (4, 0, 0, 4, 3, 0, 7),
    (4, 0, 0, 4, 3, 4, 7),
    (3, 0, 3, 3, 0, 3, 7),
    (3, 0, 3, 3, 0, 4, 7),
    (6, 3, 6, 7, 7, 4, 7),
]
N = [
    (0, 0, 0, 0, 0, 5, 7),
    (0, 0, 0, 0, 3, 1, 7),
    (0, 0, 0, 3, 0, 3, 7),
]
B = [
    (0, 0, 0, 0, 0, 0, 2),
    (0, 0, 0, 0, 0, 0, 3),
    (0, 0, 0, 0, 0, 1, 1),
    (0, 0, 0, 1, 0, 0, 2),
    (0, 0, 0, 0, 0, 0, 4),
    (0, 0, 0, 0, 0, 0, 7),
    (0, 0, 0, 0, 3, 0, 2),
    (0, 0, 0, 0, 3, 0, 3),
    (0, 0, 0, 1, 0, 0, 4),
    (0, 0, 0, 2, 0, 0, 3),
    (0, 0, 0, 3, 0, 0, 2),
    (0, 0, 0, 0, 0, 0, 6),
    (0, 0, 0, 1, 0, 0, 7),
    (0, 0, 0, 4, 0, 0, 2),
    (0, 0, 0, 1, 1, 0, 3),
    (0, 0, 0, 2, 0, 0, 4),
    (0, 0, 0, 3, 0, 0, 3),
    (0, 0, 0, 4, 0, 0, 3),
    (0, 0, 0, 3, 0, 1, 3),
    (0, 0, 0, 4, 0, 1, 2),
    (0, 0, 0, 4, 0, 2, 2),
    (0, 0, 0, 4, 0, 3, 2),
    (0, 0, 0, 4, 0, 4, 2),
    (0, 0, 0, 5, 0, 0, 3),
    (0, 0, 0, 0, 3, 1, 7),
    (0, 0, 0, 5, 0, 1, 3),
    (0, 0, 0, 5, 0, 2, 3),
    (0, 0, 0, 5, 0, 3, 3),
    (0, 0, 0, 5, 0, 4, 3),
    (0, 0, 0, 6, 0, 0, 3),
    (0, 0, 0, 6, 0, 1, 3),
    (0, 0, 0, 6, 0, 2, 3),
    (0, 0, 0, 6, 0, 3, 3),
    (0, 0, 0, 6, 0, 4, 3),
    (0, 0, 0, 7, 0, 0, 3),
    (0, 0, 0, 7, 0, 1, 3),
    (0, 0, 0, 7, 0, 2, 3),
    (0, 0, 0, 7, 0, 3, 3),
    (0, 0, 0, 7, 0, 4, 3),
    (0, 0, 0, 0, 0, 3, 7),
    (0, 0, 0, 0, 0, 4, 7),
    (0, 0, 0, 0, 0, 5, 7),
    (0, 0, 0, 0, 0, 6, 7),
    (0, 0, 0, 0, 0, 7, 7),
    (0, 0, 0, 0, 0, 3, 6),
    (0, 0, 0, 0, 0, 4, 6),
    (0, 0, 0, 0, 0, 5, 6),
    (0, 0, 0, 0, 0, 6, 6),
    (0, 0, 0, 0, 0, 7, 6),
    (0, 0, 0, 0, 0, 3, 5),
    (0, 0, 0, 0, 0, 4, 5),
    (0, 0, 0, 0, 0, 5, 5),
    (0, 0, 0, 0, 0, 6, 5),
    (0, 0, 0, 0, 0, 7, 5),
    (0, 0, 0, 0, 0, 3, 4),
    (0, 0, 0, 0, 0, 4, 4),
    (0, 0, 0, 0, 0, 5, 4),
    (0, 0, 0, 0, 0, 6, 4),
    (0, 0, 0, 0, 0, 7, 4),
    (0, 0, 0, 0, 0, 3, 3),
    (0, 0, 0, 0, 0, 4, 3),
    (0, 0, 0, 0, 0, 5, 3),
    (0, 0, 0, 0, 0, 6, 3),
    (0, 0, 0, 0, 0, 7, 3),
    (0, 0, 0, 0, 0, 3, 2),
    (0, 0, 0, 0, 0, 4, 2),
    (0, 0, 0, 0, 0, 5, 2),
    (0, 0, 0, 0, 0, 6, 2),
    (0, 0, 0, 0, 0, 7, 2),
    (0, 0, 0, 0, 0, 3, 1),
    (0, 0, 0, 0, 0, 4, 1),
    (0, 0, 0, 0, 0, 5, 1),
    (0, 0, 0, 0, 0, 6, 1),
    (0, 0, 0, 0, 0, 7, 1),
    (0, 0, 0, 0, 0, 2, 2),
]
BUDGET = {i: (2 if i in (10, 15) else 1) for i in range(1, 16)}

C_POLICY = {
    1: {"S6-7": ("S6-7", "B65"), "H5-7": ("V6-6", "B45")},
    2: {"S6-7": ("S6-7", "B67"), "H5-7": ("V6-6", "B42")},
    3: {"S5-6": ("S6-7", "B70"), "S6-7": ("S5-6", "B71"),
        "H4-6": ("V7-7", "B42"), "H5-7": ("V4-4", "B55")},
    4: {"S6-7": ("S6-7", "B68"), "H4-6": ("V7-7", "B42"),
        "H5-7": ("V4-4", "B55")},
    5: {"S6-7": ("S6-7", "B68"), "H4-6": ("V7-7", "B42"),
        "H5-7": ("V4-4", "B55")},
    6: {"S4-5": ("V5-5", "B31"), "H4-6": ("V7-7", "B6"),
        "H5-7": ("V4-4", "B55")},
    7: {"S4-5": ("V5-5", "B31"), "S6-7": ("S6-7", "B69"),
        "H4-6": ("V7-7", "B6"), "H5-7": ("V4-4", "B55")},
    8: {"S6-7": ("S6-7", "B65"), "H5-7": ("V6-6", "B45")},
    9: {"S6-7": ("S6-7", "B67"), "H5-7": ("V6-6", "B42")},
    10: {"S1-2": ("S2-3", "C1"), "S2-3": ("S2-3", "C2"),
         "S3-4": ("V3-3", "C3"), "S4-5": ("V5-5", "C4"),
         "S5-6": ("S5-6", "B72"), "S6-7": ("S5-6", "B73"),
         "H1-3": ("V2-2", "C5"), "H2-4": ("V5-5", "C6"),
         "H3-5": ("V5-5", "C7"), "H4-6": ("V5-5", "C7"),
         "H5-7": ("V4-4", "C8")},
    11: {"S4-5": ("V5-5", "B31"), "H4-6": ("V7-7", "B6"),
         "H5-7": ("V4-4", "B55")},
    12: {"S4-5": ("V5-5", "B31"), "S6-7": ("S6-7", "B69"),
         "H4-6": ("V7-7", "B6"), "H5-7": ("V4-4", "B55")},
    13: {"S3-4": ("V4-4", "B49"), "S6-7": ("S6-7", "B74"),
         "H3-5": ("V7-7", "B41"), "H4-6": ("V1-1", "B26"),
         "H5-7": ("V4-4", "B4")},
    14: {"S3-4": ("V4-4", "B49"), "S6-7": ("S6-7", "B74"),
         "H3-5": ("V7-7", "B41"), "H4-6": ("V1-1", "B26"),
         "H5-7": ("V4-4", "B4")},
    15: {"S1-2": ("V3-3", "C10"), "S2-3": ("V1-1", "C11"),
         "S3-4": ("S3-4", "C12"), "S4-5": ("S4-5", "C12"),
         "S5-6": ("V7-7", "C13"), "S6-7": ("V4-4", "C14"),
         "H1-3": ("V1-1", "C10"), "H2-4": ("V1-1", "C10"),
         "H3-5": ("V1-1", "C11"), "H4-6": ("V4-4", "C12"),
         "H5-7": ("V1-1", "C9")},
}
N_POLICY = {
    1: {"S6-7": ("V7-7", "B12"), "H5-7": ("V6-6", "B6")},
    2: {"S5-6": ("V6-6", "B25"), "S6-7": ("V7-7", "B25"),
        "H4-6": ("V7-7", "B6"), "H5-7": ("V4-4", "B7")},
    3: {"H4-6": ("V7-7", "B3"), "H5-7": ("V4-4", "B4")},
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
