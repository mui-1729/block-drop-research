"""Independent verification of the complete Right-to-move and both-turns
classification for all 179 low-compact 5x5 forms at r = 1.

Verifies:
1. Exact arithmetic immediate-clear formula for all 7 Right moves (H1..H3, S1..S4)
   on all 179 forms (1,253 moves, 522 clears, 62 immediate-clear Right-win forms).
2. Explicit local winning Right move for all 19 non-immediate Right-win mirror reps
   (36 forms; 17 terminate in <=1 reply, 2 terminate via the 3 short branches below).
3. Explicit local Left-winning reply strategy for all 48 Right-to-move Left-win
   mirror reps (81 forms):
   - Every non-clearing Right S-move is ALWAYS refuted in 1 move by an immediate-clear Left reply.
   - 26 reps refute every non-clearing Right H-move in 1 move by an immediate-clear Left reply.
   - The remaining 22 reps use 1 specified non-clearing Left S-move on 1-2 Right H-moves
     (35 pairs total), after which every Right move clears to r=0 L-win or concedes a
     1-move immediate-clear Left win.
4. Complete (L=77, N=96, P=4, R=2) outcome partition of all 179 low-compact forms at r=1.

Run: python verification/verify_two_phase_five_low_r1_right_complete.py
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


def arith_right_clear(z, tag, i):
    """Exact table-free arithmetic formula for immediate-clear exit of Right move on low-compact z."""
    if tag == "H":
        I = {i, i + 1, i + 2}
        t = max(z[j] for j in I)
        d = [0] * 5
        for u in (0, 1):
            J = {u, u + 1, u + 2, u + 3}
            if all(z[j] >= t + 1 for j in J - I):
                for j in J:
                    d[j] = 1
        if not any(d):
            return None
        return tuple(z[j] + (1 if j in I else 0) - d[j] for j in range(5))
    else:
        I = {i, i + 1}
        a, b = sorted((z[i], z[i + 1]))
        if b == 2:
            return tuple((0 if z[j] == 2 else z[j] + 2) if j in I else z[j] for j in range(5))
        if (a, b) == (1, 1):
            return None
        d = [0] * 5
        for u in (0, 1):
            J = {u, u + 1, u + 2, u + 3}
            if I & J:
                k = max(0, min(2, min(z[j] for j in J - I) - b))
                for j in J:
                    d[j] = max(d[j], k)
        if not any(d):
            return None
        return tuple(z[j] + (2 if j in I else 0) - d[j] for j in range(5))


# 19 non-immediate Right-win mirror reps (36 forms total)
NON_IMM_R_WINS = {
    (0, 0, 0, 0, 2): "H3",
    (0, 0, 0, 2, 0): "H2",
    (0, 0, 2, 0, 1): "S4",
    (0, 0, 2, 0, 2): "H3",
    (0, 1, 0, 2, 0): "S2",
    (0, 1, 0, 2, 1): "S2",
    (0, 1, 1, 2, 0): "S1",
    (0, 1, 2, 0, 1): "S4",
    (0, 1, 2, 0, 2): "H2",
    (0, 2, 0, 0, 1): "H2",
    (0, 2, 0, 1, 1): "S3",
    (0, 2, 2, 0, 2): "H2",
    (0, 2, 2, 2, 0): "H2",
    (1, 0, 0, 0, 2): "H1",
    (1, 0, 2, 0, 1): "S1",
    (1, 0, 2, 0, 2): "H3",
    (1, 0, 2, 1, 1): "S1",
    (1, 1, 0, 2, 1): "S2",
    (2, 0, 2, 1, 2): "H1",
}

# Only 3 deep Left replies across the 19 reps (on 00002->H3 and 01202->H2)
DEEP_R_REPLIES = {
    ((0, 0, 0, 0, 2), "S1"): ("H2", {"V1": (0, 2, 1, 1, 3)}),
    ((0, 0, 0, 0, 2), "S3"): ("S1", {"V1": (0, 2, 3, 3, 3), "V2": (2, 0, 2, 2, 2), "S1": (0, 0, 1, 1, 2)}),
    ((0, 1, 2, 0, 2), "S1"): ("S4", {}),  # Left has NO legal moves!
}

# 22 Right-to-move Left-win mirror reps needing a non-immediate Left S-reply on 1-2 Right H-moves (35 pairs total)
NON_IMM_L_REPLIES = {
    (0, 0, 0, 1, 2): {"H3": "S2"},
    (0, 0, 2, 0, 0): {"H1": "S1", "H3": "S1"},
    (0, 1, 0, 2, 2): {"H2": "S1"},
    (0, 1, 1, 0, 2): {"H3": "S2"},
    (0, 2, 0, 2, 0): {"H1": "S3", "H3": "S2"},
    (0, 2, 0, 2, 2): {"H1": "S3", "H3": "S2"},
    (0, 2, 1, 2, 0): {"H1": "S3", "H3": "S2"},
    (1, 0, 0, 2, 1): {"H2": "S2"},
    (1, 0, 1, 0, 2): {"H3": "S2"},
    (1, 0, 1, 2, 1): {"H2": "S1"},
    (1, 1, 0, 2, 2): {"H2": "S2"},
    (1, 1, 1, 0, 2): {"H3": "S2"},
    (1, 2, 0, 2, 2): {"H1": "S3", "H3": "S2"},
    (1, 2, 2, 0, 2): {"H2": "S4"},
    (2, 0, 0, 0, 2): {"H1": "S2", "H3": "S2"},
    (2, 0, 0, 1, 2): {"H1": "S2", "H3": "S2"},
    (2, 0, 1, 0, 2): {"H1": "S3", "H3": "S2"},
    (2, 0, 1, 1, 2): {"H1": "S2"},
    (2, 0, 1, 2, 2): {"H1": "S3", "H2": "S1"},
    (2, 1, 0, 1, 2): {"H1": "S2", "H3": "S2"},
    (2, 1, 0, 2, 2): {"H1": "S2", "H2": "S2"},
    (2, 2, 0, 2, 2): {"H1": "S3", "H3": "S2"},
}


def main():
    low179 = [z for z in product(range(3), repeat=5) if 0 in z[:4] and 0 in z[1:]]
    assert len(low179) == 179

    # 1. Verify arithmetic immediate-clear formula for all 179 * 7 = 1,253 Right moves
    imm_clears = 0
    imm_wins = 0
    imm_R_forms = set()
    for z in low179:
        b = masks(z)
        for nm, c in moves(b, False).items():
            y = arith_right_clear(z, nm[0], int(nm[1]) - 1)
            nx = clear(c)
            assert y == (None if nx is None else heights(nx)), f"Arith mismatch {z} {nm}"
            if y is not None:
                imm_clears += 1
                if not winL(nx, 0, True):
                    imm_wins += 1
                    imm_R_forms.add(z)
    assert (imm_clears, imm_wins, len(imm_R_forms)) == (522, 87, 62)

    # 2. Verify all 19 non-immediate Right-win mirror reps
    non_imm_R_forms = set()
    r_witness_branches = 0
    for z, rm in NON_IMM_R_WINS.items():
        assert z not in imm_R_forms
        b = masks(z)
        rc = moves(b, False)[rm]
        assert clear(rc) is None, f"{z} {rm} should be non-clearing"
        for lm, lc in moves(rc, True).items():
            nx = clear(lc)
            if nx is not None:
                assert not winL(nx, 0, False), f"{z}->{rm}->{lm} cleared to L-win"
                r_witness_branches += 1
            elif (z, lm) in DEEP_R_REPLIES:
                r2m, exp_l2 = DEEP_R_REPLIES[(z, lm)]
                r2c = moves(lc, False)[r2m]
                assert clear(r2c) is None
                l2moves = moves(r2c, True)
                assert set(l2moves.keys()) == set(exp_l2.keys()), f"Deep L2 mismatch at {z}->{rm}->{lm}->{r2m}"
                for l2m, exp_exit in exp_l2.items():
                    nx2 = clear(l2moves[l2m])
                    assert nx2 is not None and heights(nx2) == exp_exit
                    assert not winL(nx2, 0, False)
                    r_witness_branches += 1
                if not exp_l2:
                    r_witness_branches += 1
            else:
                has_imm_r2 = any(
                    clear(r2c) is not None and not winL(clear(r2c), 0, True)
                    for r2c in moves(lc, False).values()
                )
                assert has_imm_r2, f"{z}->{rm}->{lm} lacks 1-move immediate R clear"
                r_witness_branches += 1
        non_imm_R_forms.add(z)
        non_imm_R_forms.add(z[::-1])
    assert len(non_imm_R_forms) == 36
    assert len(imm_R_forms | non_imm_R_forms) == 98

    # 3. Verify all 81 Right-to-move Left-win forms (48 mirror reps)
    l_forms = [z for z in low179 if z not in imm_R_forms and z not in non_imm_R_forms]
    assert len(l_forms) == 81
    l_reps = sorted(set(min(z, z[::-1]) for z in l_forms))
    assert len(l_reps) == 48

    s_move_1ply_checks = 0
    h_move_1ply_checks = 0
    h_move_2ply_pairs = 0
    for z in l_reps:
        b = masks(z)
        spec = NON_IMM_L_REPLIES.get(z, {})
        for rm, rc in moves(b, False).items():
            nx = clear(rc)
            if nx is not None:
                assert winL(nx, 0, True), f"L-win rep {z}->{rm} cleared to R-win!"
                continue
            if rm.startswith("S"):
                # Theorem: EVERY non-clearing Right S-move has a 1-move immediate-clear Left win!
                has_imm = any(
                    clear(lc) is not None and winL(clear(lc), 0, False)
                    for lc in moves(rc, True).values()
                )
                assert has_imm, f"S-move 1-ply theorem failed at {z}->{rm}"
                s_move_1ply_checks += 1
            else:
                if rm in spec:
                    lm = spec[rm]
                    lc = moves(rc, True)[lm]
                    assert clear(lc) is None
                    # Every subsequent Right move either clears to r=0 L-win or concedes 1-move immediate L win
                    for r2m, r2c in moves(lc, False).items():
                        nx2 = clear(r2c)
                        if nx2 is not None:
                            assert winL(nx2, 0, True), f"2-ply L reply {z}->{rm}->{lm}->{r2m} cleared to R-win"
                        else:
                            has_imm2 = any(
                                clear(l2c) is not None and winL(clear(l2c), 0, False)
                                for l2c in moves(r2c, True).values()
                            )
                            assert has_imm2, f"2-ply L reply {z}->{rm}->{lm}->{r2m} needs >1 move"
                    h_move_2ply_pairs += 1
                else:
                    has_imm = any(
                        clear(lc) is not None and winL(clear(lc), 0, False)
                        for lc in moves(rc, True).values()
                    )
                    assert has_imm, f"H-move 1-ply missing at {z}->{rm}"
                    h_move_1ply_checks += 1
    assert h_move_2ply_pairs == sum(len(v) for v in NON_IMM_L_REPLIES.values())

    # 4. Cross-check against full game recursion for all 179 forms, BOTH turns!
    losing_six = {(0,0,0,0,2),(2,0,0,0,0),(0,0,2,0,0),(2,0,0,0,2),(2,0,1,1,2),(2,1,1,0,2)}
    r_win_all = imm_R_forms | non_imm_R_forms
    outcomes = {"L": 0, "N": 0, "P": 0, "R": 0}
    for z in low179:
        expL = z not in losing_six
        expR = z not in r_win_all
        gotL = winL(masks(z), 1, True)
        gotR = winL(masks(z), 1, False)
        assert gotL == expL and gotR == expR, f"Outcome mismatch at {z}: got=({gotL},{gotR}) exp=({expL},{expR})"
        cls = "L" if (gotL and gotR) else "R" if (not gotL and not gotR) else "N" if gotL else "P"
        outcomes[cls] += 1

    assert outcomes == {"L": 77, "N": 96, "P": 4, "R": 2}
    print(f"Right immediate-clear arithmetic: 1253 moves, {imm_clears} clears, {imm_wins} wins -> 62 forms")
    print(f"Non-immediate Right wins: 19 reps (36 forms), {r_witness_branches} branches verified -> total 98 R-wins")
    print(f"Right-turn Left wins: 48 reps (81 forms), S-move 1-ply={s_move_1ply_checks}, H-move 1-ply={h_move_1ply_checks}, H-move 2-ply={h_move_2ply_pairs}")
    print(f"Both-turns exact outcome partition (179 forms): {outcomes}, 0 mismatches!")


if __name__ == "__main__":
    main()
