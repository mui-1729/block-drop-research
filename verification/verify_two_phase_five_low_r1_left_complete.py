"""Independent verification of the complete Left-to-move classification
for all 179 low-compact 5x5 forms at r = 1.

Unifies:
- 161 immediate-clear Left wins (two-phase-five-low-r1-immediate-left-and-sparse.md)
- 12 non-immediate Left wins (two-phase-five-low-r1-safe-left-witnesses.md)
- 6 Left losses (4 mirror reps: 00002, 00200, 20002, 20112) proved here via explicit
  local Right refutation witnesses referencing only the proved r=0 formula.

Run: python verification/verify_two_phase_five_low_r1_left_complete.py
"""
from functools import lru_cache
from itertools import product


def clear(b):
    d = [0] * 5
    for i, x in enumerate(b):
        y = x & (x >> 1) & (x >> 2) & (x >> 3)
        d[i] |= y | (y << 1) | (y << 2) | (y << 3)
    for i in range(2):
        y = b[i] & b[i + 1] & b[i + 2] & b[i + 3]
        for j in range(i, i + 4):
            d[j] |= y
    if not any(d):
        return None
    return tuple((1 << (b[i] & ~d[i]).bit_count()) - 1 for i in range(5))


def moves(b, left):
    out = {}
    pieces = [("V", 1, 3), ("S", 2, 2)] if left else [("H", 3, 1), ("S", 2, 2)]
    for tag, w, h in pieces:
        for i in range(6 - w):
            t = max(b[j].bit_length() for j in range(i, i + w))
            if t + h > 5:
                continue
            c = list(b)
            m = ((1 << h) - 1) << t
            for j in range(i, i + w):
                c[j] |= m
            out[f"{tag}{i + 1}"] = tuple(c)
    return out


def step(c, r):
    while r > 0:
        nx = clear(c)
        if nx is None:
            break
        c = nx
        r -= 1
    return c, r


@lru_cache(None)
def winL(b, r, left):
    if r == 0:
        b = tuple((1 << x.bit_length()) - 1 for x in b)
    rb = b[::-1]
    if rb < b:
        b = rb
    if left:
        return any(winL(*step(c, r), False) for c in moves(b, True).values())
    return all(winL(*step(c, r), True) for c in moves(b, False).values())


def masks(z):
    return tuple((1 << h) - 1 for h in z)


def heights(b):
    return tuple(x.bit_count() for x in b)


# Explicit local Right refutation table for the 4 losing mirror representatives.
# Each entry maps Left move -> either None (Left clears immediately to r=0 R-turn loss)
# or Right move name (Right clears immediately to r=0 L-turn loss),
# or ("H2", subtable) for the single 2-move branch 00002 -> S2 -> H2.
REFUTATIONS = {
    (0, 0, 0, 0, 2): {
        "V1": ("S4", (3, 0, 0, 2, 0)),
        "V2": ("S1", (2, 0, 0, 0, 2)),
        "V3": ("H3", (0, 0, 0, 1, 3)),
        "V4": ("S3", (0, 0, 2, 0, 2)),
        "V5": (None, (0, 0, 0, 0, 0)),
        "S1": ("S3", (0, 0, 0, 0, 0)),
        "S2": (
            "H2",
            {
                "V1": (None, (2, 2, 2, 0, 2)),
                "V5": (None, (0, 2, 2, 0, 0)),
                "S1": (None, (2, 0, 3, 1, 2)),
                "S2": (None, (0, 0, 0, 1, 2)),
                "S3": (None, (0, 3, 0, 3, 2)),
                "S4": ("H1", (0, 0, 0, 2, 3)),
            },
        ),
        "S3": ("S1", (0, 0, 0, 0, 0)),
        "S4": (None, (0, 0, 0, 2, 0)),
    },
    (0, 0, 2, 0, 0): {
        "V1": ("H2", (2, 0, 2, 0, 0)),
        "V2": ("S1", (2, 0, 2, 0, 0)),
        "V3": (None, (0, 0, 0, 0, 0)),
        "V4": ("S4", (0, 0, 2, 0, 2)),
        "V5": ("H2", (0, 0, 2, 0, 2)),
        "S1": ("S4", (0, 0, 0, 0, 0)),
        "S2": (None, (0, 2, 0, 0, 0)),
        "S3": (None, (0, 0, 0, 2, 0)),
        "S4": ("S1", (0, 0, 0, 0, 0)),
    },
    (2, 0, 0, 0, 2): {
        "V1": (None, (0, 0, 0, 0, 2)),
        "V2": ("H1", (3, 0, 1, 0, 2)),
        "V3": ("H1", (3, 1, 0, 0, 2)),
        "V4": ("H3", (2, 0, 1, 0, 3)),
        "V5": (None, (2, 0, 0, 0, 0)),
        "S1": (None, (0, 2, 0, 0, 2)),
        "S2": ("S2", (2, 0, 0, 0, 2)),
        "S3": ("S3", (2, 0, 0, 0, 2)),
        "S4": (None, (2, 0, 0, 2, 0)),
    },
    (2, 0, 1, 1, 2): {
        "V1": (None, (0, 0, 1, 1, 2)),
        "V2": (None, (1, 2, 0, 0, 1)),
        "V3": (None, (2, 0, 0, 1, 2)),
        "V4": (None, (2, 0, 1, 0, 2)),
        "V5": (None, (2, 0, 1, 1, 0)),
        "S1": (None, (0, 2, 1, 1, 2)),
        "S2": ("S2", (2, 0, 0, 1, 2)),
        "S3": ("S3", (2, 0, 0, 0, 2)),
        "S4": (None, (2, 0, 1, 3, 0)),
    },
}

LOSING_SIX = {
    (0, 0, 0, 0, 2),
    (2, 0, 0, 0, 0),
    (0, 0, 2, 0, 0),
    (2, 0, 0, 0, 2),
    (2, 0, 1, 1, 2),
    (2, 1, 1, 0, 2),
}


def verify_branch(b, table):
    lmoves = moves(b, True)
    assert set(lmoves.keys()) == set(table.keys()), f"Move set mismatch: {lmoves.keys()} vs {table.keys()}"
    checks = 0
    for lm, spec in table.items():
        c = lmoves[lm]
        nx = clear(c)
        if spec[0] is None:
            assert nx is not None and heights(nx) == spec[1], f"{lm}: expected clear {spec[1]}, got {nx}"
            assert not winL(nx, 0, False), f"{lm}: exit {spec[1]} is not r=0 R-turn loss"
            checks += 1
        elif isinstance(spec[1], tuple):
            assert nx is None, f"{lm}: expected non-clearing"
            rm, exp_exit = spec
            rc = moves(c, False)[rm]
            rnx = clear(rc)
            assert rnx is not None and heights(rnx) == exp_exit, f"{lm}->{rm}: expected {exp_exit}, got {rnx}"
            assert not winL(rnx, 0, True), f"{lm}->{rm}: exit {exp_exit} is not r=0 L-turn loss"
            checks += 1
        else:
            assert nx is None
            rm, subtable = spec
            rc = moves(c, False)[rm]
            assert clear(rc) is None, f"{lm}->{rm}: expected non-clearing"
            checks += verify_branch(rc, subtable)
    return checks


def main():
    low179 = [z for z in product(range(3), repeat=5) if 0 in z[:4] and 0 in z[1:]]
    assert len(low179) == 179

    # 1. Verify exact refutation witnesses for all 4 losing mirror reps
    witness_checks = 0
    for z, table in REFUTATIONS.items():
        witness_checks += verify_branch(masks(z), table)

    # 2. Verify complete 179-form Left-to-move theorem: winL(z, 1, True) iff z not in LOSING_SIX
    for z in low179:
        got = winL(masks(z), 1, True)
        exp = z not in LOSING_SIX
        assert got == exp, f"Mismatch at {z}: got={got}, exp={exp}"

    # 3. Also report exact (L, N, P, R) partition of all 179 forms at r=1
    counts = {"L": [], "N": [], "P": [], "R": []}
    for z in low179:
        l_turn = winL(masks(z), 1, True)
        r_turn = winL(masks(z), 1, False)
        cls = "L" if (l_turn and r_turn) else "R" if (not l_turn and not r_turn) else "N" if l_turn else "P"
        counts[cls].append("".join(map(str, z)))

    print(f"All 179 low-compact 5x5 forms at r=1 (Left-to-move): 173 L-wins, 6 R-wins, 0 mismatches")
    print(f"Verified {witness_checks} explicit refutation branches across 4 losing mirror reps")
    print(f"Both-turns outcome counts among 179 forms: L={len(counts['L'])}, N={len(counts['N'])}, P={len(counts['P'])}, R={len(counts['R'])}")
    print("P forms:", counts["P"])
    print("R forms:", counts["R"])


if __name__ == "__main__":
    main()
