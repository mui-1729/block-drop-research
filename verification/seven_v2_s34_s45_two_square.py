"""Verify the finite S(3,4)/S(4,5) branch certificate for the 7x7 game.

Only 15 C states and 41 B states are checked. No 8**7 position-space
enumeration or dynamic-programming solve is performed.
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


A = (7, 4, 5, 5, 7, 4, 7)
C = [
    (0, 0, 0, 0, 5, 4, 4),
    (0, 0, 0, 0, 4, 4, 7),
    (2, 0, 0, 3, 0, 4, 7),
    (2, 0, 0, 1, 4, 4, 7),
    (2, 2, 0, 0, 5, 4, 7),
    (2, 2, 0, 0, 7, 4, 7),
    (3, 0, 3, 1, 4, 4, 7),
    (2, 0, 0, 5, 5, 4, 7),
    (2, 0, 0, 5, 7, 4, 7),
    (3, 0, 3, 5, 5, 4, 7),
    (3, 0, 3, 5, 7, 4, 7),
    (7, 4, 0, 3, 5, 4, 7),
    (7, 4, 4, 1, 4, 4, 7),
    (7, 4, 0, 3, 7, 4, 7),
    (7, 4, 5, 5, 7, 4, 7),
]
B = [
    (0, 0, 0, 0, 0, 0, 2),
    (0, 0, 0, 0, 2, 0, 0),
    (0, 0, 0, 3, 0, 0, 2),
    (0, 0, 2, 1, 0, 0, 2),
    (2, 0, 0, 1, 0, 0, 2),
    (0, 0, 0, 0, 3, 0, 3),
    (2, 0, 0, 0, 0, 0, 4),
    (2, 2, 0, 0, 0, 0, 3),
    (0, 0, 2, 1, 3, 0, 3),
    (0, 0, 5, 0, 0, 2, 2),
    (2, 0, 0, 1, 3, 0, 3),
    (2, 0, 0, 5, 0, 0, 2),
    (0, 0, 3, 0, 0, 0, 7),
    (2, 2, 0, 0, 3, 0, 3),
    (0, 0, 7, 0, 0, 2, 2),
    (2, 2, 0, 0, 0, 0, 7),
    (1, 1, 3, 1, 3, 0, 3),
    (2, 0, 0, 5, 0, 3, 3),
    (2, 0, 0, 5, 3, 0, 3),
    (2, 0, 0, 5, 0, 0, 7),
    (3, 0, 2, 2, 0, 0, 7),
    (2, 0, 0, 3, 0, 3, 7),
    (2, 2, 4, 0, 0, 0, 7),
    (3, 0, 3, 0, 0, 2, 7),
    (2, 0, 0, 3, 0, 4, 7),
    (3, 0, 3, 5, 0, 3, 3),
    (3, 0, 1, 1, 5, 1, 7),
    (3, 0, 3, 3, 0, 3, 7),
    (7, 1, 0, 0, 0, 4, 7),
    (2, 2, 5, 3, 0, 1, 7),
    (3, 0, 1, 1, 7, 1, 7),
    (3, 0, 3, 3, 0, 4, 7),
    (7, 0, 0, 2, 0, 4, 7),
    (7, 0, 0, 3, 0, 4, 7),
    (7, 1, 0, 1, 1, 4, 7),
    (2, 2, 7, 3, 0, 1, 7),
    (7, 0, 0, 1, 4, 4, 7),
    (7, 0, 0, 5, 5, 4, 7),
    (7, 0, 3, 3, 5, 4, 7),
    (7, 0, 0, 5, 7, 4, 7),
    (7, 0, 3, 3, 7, 4, 7),
]
BUDGET = {i: (2 if i in (13, 15) else 1) for i in range(1, 16)}

C_POLICY = {
    1: {"S5-6": ("S6-7", "B2"), "S6-7": ("S5-6", "B1"),
        "H5-7": ("V6-6", "B6")},
    2: {"S5-6": ("S6-7", "B2"), "S6-7": ("S5-6", "B1"),
        "H5-7": ("V6-6", "B6")},
    3: {"S6-7": ("S6-7", "B3")},
    4: {"S5-6": ("S6-7", "B4"), "S6-7": ("S5-6", "B5"),
        "H4-6": ("V7-7", "B7"), "H5-7": ("V6-6", "B11")},
    5: {"S1-2": ("V7-7", "C1"), "S5-6": ("S5-6", "B16"),
        "S6-7": ("S6-7", "B10"), "H5-7": ("V6-6", "B14")},
    6: {"S1-2": ("V5-5", "C2"), "S5-6": ("S5-6", "B16"),
        "S6-7": ("S6-7", "B15"), "H5-7": ("V6-6", "B14")},
    7: {"S5-6": ("S6-7", "B9"), "S6-7": ("S5-6", "B11"),
        "H3-5": ("S6-7", "B8"), "H4-6": ("V1-1", "B13"),
        "H5-7": ("S6-7", "B17")},
    8: {"S4-5": ("V5-5", "C3"), "S5-6": ("S5-6", "B20"),
        "S6-7": ("S5-6", "B12"), "H4-6": ("V5-5", "B22"),
        "H5-7": ("V5-5", "B18")},
    9: {"S4-5": ("V5-5", "C3"), "S5-6": ("S5-6", "B20"),
        "S6-7": ("S5-6", "B12"), "H4-6": ("V5-5", "B22"),
        "H5-7": ("V5-5", "B18")},
    10: {"S3-4": ("V6-6", "B27"), "S4-5": ("V5-5", "B32"),
         "S5-6": ("S4-5", "B24"), "S6-7": ("S5-6", "B19"),
         "H3-5": ("S5-6", "B21"), "H4-6": ("V5-5", "B28"),
         "H5-7": ("V5-5", "B26")},
    11: {"S3-4": ("V6-6", "B31"), "S4-5": ("V5-5", "B32"),
         "S5-6": ("S4-5", "B24"), "S6-7": ("S5-6", "B19"),
         "H3-5": ("S5-6", "B21"), "H4-6": ("V5-5", "B28"),
         "H5-7": ("V5-5", "B26")},
    12: {"S1-2": ("V4-4", "C5"), "S4-5": ("V2-2", "B35"),
         "S5-6": ("S5-6", "B34"), "S6-7": ("V2-2", "B30"),
         "H4-6": ("S5-6", "B33"), "H5-7": ("V6-6", "B32")},
    13: {"S1-2": ("S2-3", "C4"), "S2-3": ("S2-3", "B37"),
         "S5-6": ("S5-6", "B37"), "S6-7": ("S5-6", "C4"),
         "H1-3": ("V2-2", "C7"), "H2-4": ("S6-7", "B23"),
         "H3-5": ("V2-2", "B29"), "H4-6": ("S1-2", "B23"),
         "H5-7": ("V6-6", "C7")},
    14: {"S1-2": ("V4-4", "C6"), "S4-5": ("V2-2", "B35"),
         "S5-6": ("S5-6", "B34"), "S6-7": ("V2-2", "B36"),
         "H4-6": ("S5-6", "B33"), "H5-7": ("V6-6", "B32")},
    15: {"S1-2": ("S2-3", "C9"), "S2-3": ("S2-3", "B40"),
         "S3-4": ("V3-3", "C14"), "S4-5": ("V5-5", "C12"),
         "S5-6": ("S5-6", "B38"), "S6-7": ("S5-6", "C8"),
         "H1-3": ("V2-2", "C11"), "H2-4": ("V2-2", "B41"),
         "H3-5": ("V4-4", "C13"), "H4-6": ("V6-6", "B39"),
         "H5-7": ("V6-6", "C10")},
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
    assert counts == {"t>q": 33, "no right move": 4, "no S and t>=q": 4}
    return counts


def verify():
    c_map = {x: f"C{i}" for i, x in enumerate(C, 1)}
    b_map = {x: f"B{i}" for i, x in enumerate(B, 1)}
    assert len(C) == 15 and len(B) == 41
    assert all(canon(x) == x for x in C + B)
    assert BUDGET == {i: (2 if i in (13, 15) else 1) for i in range(1, 16)}

    opening = (7, 4, 7, 7, 7, 7, 7)
    rm_open = legal_moves(opening, "R")
    after_s34 = apply_move(rm_open["S3-4"], "V6-6")
    after_s45 = apply_move(rm_open["S4-5"], "V6-6")
    assert canon(after_s34) == A and canon(after_s45) == A

    total = 0
    for i, x in enumerate(C, 1):
        rm = legal_moves(x, "R")
        policy = C_POLICY[i]
        assert set(rm) == set(policy), ("incomplete C row", i, set(rm), set(policy))
        for right_move, (left_move, target) in policy.items():
            z = apply_move(rm[right_move], left_move)
            assert sum(z) < sum(x)
            cost = 1 if left_move.startswith("S") else 0
            if target.startswith("C"):
                target_state = C[int(target[1:]) - 1]
                assert c_map.get(canon(z)) == target
                assert cost + BUDGET[int(target[1:])] <= BUDGET[i]
            else:
                assert b_map.get(canon(z)) == target
                assert cost <= BUDGET[i]
            total += 1
    base_counts = verify_base()
    assert total == 80
    return total, base_counts


if __name__ == "__main__":
    edges, base_counts = verify()
    print("C states=15, B states=41, C right replies=", edges)
    print("C budgets: 13 states at 1 square, 2 states at 2 squares")
    print("B proof classes:", base_counts)
    print("PASS: finite certificate verified; no 8**7 enumeration performed")
