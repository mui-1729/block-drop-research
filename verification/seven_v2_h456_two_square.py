"""Verify the finite H(4,5,6) branch certificate from its Markdown proof table.

This checks only the explicitly listed C/N/B certificate states and every
listed reply. It does not enumerate all 8**7 height vectors.
"""

from pathlib import Path
import re

W = 7
MOVE_RE = re.compile(r"([SH])\((\d+),(\d+)\)\s*→\s*([SV])\((\d+),(\d+)\)\s*→\s*([CNB]\d+)")


def parse_state(text):
    match = re.search(r"\((\d+(?:,\d+)*)\)", text)
    if not match:
        raise AssertionError(("missing state", text))
    return tuple(map(int, match.group(1).split(",")))


def move_name(kind, a, b):
    return f"{kind}{a}-{b}"


def parse_replies(text):
    out = {}
    for r_kind, r_a, r_b, l_kind, l_a, l_b, target in MOVE_RE.findall(text):
        right = move_name(r_kind, r_a, r_b)
        left = move_name(l_kind, l_a, l_b)
        if right in out:
            raise AssertionError(("duplicate right move", right, text))
        out[right] = (left, target)
    if not out:
        raise AssertionError(("no parsed replies", text))
    return out


def read_table_rows(doc, heading, next_heading, prefix):
    start = doc.index(heading)
    end = doc.index(next_heading, start)
    return [line for line in doc[start:end].splitlines() if line.startswith("| " + prefix)]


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


def reserve_stats(x):
    right_moves = legal_moves(x, "R")
    protected = []
    for i, height in enumerate(x):
        if height < 3:
            continue
        touched = any(
            int(name[1:].split("-")[0]) - 1 <= i < int(name[1:].split("-")[1])
            for name in right_moves
        )
        if not touched:
            protected.append(i)
    t = sum(x[i] // 3 for i in protected)
    core = [0 if i in protected else v for i, v in enumerate(x)]
    q = run = 0
    for height in core + [0]:
        if height > 0:
            run += 1
        else:
            q += run // 3
            run = 0
    has_s = any(name.startswith("S") for name in right_moves)
    return protected, t, q, bool(right_moves), has_s


def verify_text(doc):
    b_rows = read_table_rows(doc, "## 1. 終端集合B", "## 2. Sを使わない中間集合N", "B")
    n_rows = read_table_rows(doc, "## 2. Sを使わない中間集合N", "## 3. 予算付き中間集合C", "N")
    c_rows = read_table_rows(doc, "## 3. 予算付き中間集合C", "## 4. 有限帰納法", "C")

    B, N, C = {}, {}, {}
    b_meta = {}
    for line in b_rows:
        p = [part.strip() for part in line.strip().strip("|").split("|")]
        ident = p[0]
        state = parse_state(p[1])
        protected, t, q, has_move, has_s = reserve_stats(state)
        stated_p = [] if p[2] == "—" else [int(v) - 1 for v in p[2].split(",")]
        reason = ">" if t > q else "無" if not has_move else "=・S無"
        assert protected == stated_p, ("B protected columns", ident, protected, stated_p)
        assert (t, q, reason) == (int(p[3]), int(p[4]), p[5]), ("B stats", ident, t, q, reason, p[3:])
        assert t > q or not has_move or (not has_s and t >= q), ("not terminal", ident, state)
        B[ident] = state
        b_meta[ident] = (t, q, reason)

    for line in n_rows:
        p = [part.strip() for part in line.strip().strip("|").split("|")]
        ident, state, replies = p[0], parse_state(p[1]), parse_replies(p[2])
        N[ident] = (state, replies)

    for line in c_rows:
        p = [part.strip() for part in line.strip().strip("|").split("|")]
        ident, state, budget, replies = p[0], parse_state(p[1]), int(p[2]), parse_replies(p[3])
        C[ident] = (state, budget, replies)

    assert len(B) == 83 and len(N) == 19 and len(C) == 20
    assert len(set(B.values())) == len(B)
    assert len({v[0] for v in N.values()}) == len(N)
    assert len({v[0] for v in C.values()}) == len(C)
    assert not (set(B.values()) & {v[0] for v in N.values()})
    assert not (set(B.values()) & {v[0] for v in C.values()})
    assert not ({v[0] for v in N.values()} & {v[0] for v in C.values()})

    all_states = {**B, **{k: v[0] for k, v in N.items()}, **{k: v[0] for k, v in C.items()}}
    total_c = total_n = 0

    opening = (7, 4, 7, 7, 7, 7, 7)
    after_right = legal_moves(opening, "R")["H4-6"]
    after_left = apply_move(after_right, "V5-5")
    assert after_left == C["C1"][0], ("opening connection", after_left, C["C1"][0])

    for ident, (state, budget, policy) in C.items():
        right = legal_moves(state, "R")
        assert set(right) == set(policy), ("C right coverage", ident, set(right), set(policy))
        for right_name, (left_name, target) in policy.items():
            result = apply_move(right[right_name], left_name)
            assert sum(result) < sum(state), ("C sum decrease", ident, right_name)
            assert target in all_states, ("unknown target", ident, right_name, target)
            assert result == all_states[target], ("C target", ident, right_name, left_name, target, result, all_states[target])
            cost = 1 if left_name.startswith("S") else 0
            next_budget = C[target][1] if target in C else 0
            assert cost + next_budget <= budget, ("C budget", ident, right_name, cost, next_budget, budget)
            total_c += 1

    for ident, (state, policy) in N.items():
        right = legal_moves(state, "R")
        assert set(right) == set(policy), ("N right coverage", ident, set(right), set(policy))
        for right_name, (left_name, target) in policy.items():
            assert left_name.startswith("V"), ("N uses S", ident, right_name, left_name)
            result = apply_move(right[right_name], left_name)
            assert sum(result) < sum(state), ("N sum decrease", ident, right_name)
            assert target in all_states, ("unknown N target", ident, right_name, target)
            assert result == all_states[target], ("N target", ident, right_name, left_name, target, result, all_states[target])
            assert target not in C, ("N enters positive-budget C", ident, target)
            total_n += 1

    assert total_c == 89 and total_n == 62
    classes = {
        "t>q": sum(meta[2] == ">" for meta in b_meta.values()),
        "no right move": sum(meta[2] == "無" for meta in b_meta.values()),
        "no S and t=q": sum(meta[2] == "=・S無" for meta in b_meta.values()),
    }
    assert classes == {"t>q": 59, "no right move": 14, "no S and t=q": 10}
    return total_c, total_n, classes


if __name__ == "__main__":
    proof_path = Path(__file__).resolve().parents[1] / "proofs" / "seven-v2-h456-two-square.md"
    result = verify_text(proof_path.read_text(encoding="utf-8"))
    print("C=20 (18 budget-1, 2 budget-2), N=19, B=83")
    print("right replies:", result[0] + result[1], "(C=", result[0], "N=", result[1], ")")
    print("B terminal classes:", result[2])
    print("PASS: finite certificate verified; no 8**7 enumeration performed")
