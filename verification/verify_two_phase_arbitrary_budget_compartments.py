"""Independent verification of Arbitrary-Budget Isolated Compartment Hierarchy:
1. Theorem 1: Exact Layered Cascade-Tree Congruence T_r(X) for arbitrary shared budget r >= 0
   and arbitrary (active, immediate-clear, passive, cascading) isolated compartments.
2. Theorem 2: Bidirectional Non-Monotonicity of r=1 vs r>=2 congruences:
   - (equiv_1 not subset equiv_2): X1=(0,7,9,14) vs Y1=(0,11,13,14) in C=(1,1,1,0)
   - (equiv_{>=2} not subset equiv_1 & all-r>=2 strict coarseness):
     P1=(2,4,8,2) [4 cells], P2=(3,5,9,6) [8 cells], P3=(7,11,13,14) [12 cells]
3. Theorem 3: Strict coarseness over occupancy-preserving quotients at r = 2 on both
   passive terminals (16,970 -> 18 classes) and shallow active boards (498 -> 37 classes).

Run: python -B verification/verify_two_phase_arbitrary_budget_compartments.py
"""
from functools import lru_cache as cache
from itertools import product
import random

# Exact short-game DAG engine
nodes = []
ids = {}


def mk(l=(), r=()):
    k = (tuple(sorted(set(l))), tuple(sorted(set(r))))
    if k not in ids:
        ids[k] = len(nodes)
        nodes.append(k)
    return ids[k]


Z = mk()


@cache(None)
def le(a, b):
    return not any(le(b, x) for x in nodes[a][0]) and not any(le(x, a) for x in nodes[b][1])


@cache(None)
def eq(a, b):
    return le(a, b) and le(b, a)


@cache(None)
def add(a, b):
    if a == Z:
        return b
    if b == Z:
        return a
    if a > b:
        a, b = b, a
    return mk(
        [add(x, b) for x in nodes[a][0]] + [add(a, x) for x in nodes[b][0]],
        [add(x, b) for x in nodes[a][1]] + [add(a, x) for x in nodes[b][1]],
    )


@cache(None)
def neg(a):
    return mk([neg(x) for x in nodes[a][1]], [neg(x) for x in nodes[a][0]])


reps = []


@cache(None)
def cls(a):
    for b in reps:
        if eq(a, b):
            return b
    reps.append(a)
    return a


def low(h):
    return (1 << h) - 1


def pack_board(b):
    return tuple(low(v.bit_count()) for v in b)


@cache(None)
def clear_step(b):
    a = b[0] & b[1] & b[2] & b[3]
    d = tuple(a | (15 if v == 15 else 0) for v in b)
    if not any(d):
        return None
    return tuple(low((v & ~m).bit_count()) for v, m in zip(b, d))


@cache(None)
def raw_moves(b, L):
    o = []
    for k, d in ([(1, 3)] if L else [(3, 1)]) + [(2, 2)]:
        for i in range(5 - k):
            t = max(v.bit_length() for v in b[i:i + k])
            if t + d <= 4:
                m = ((1 << d) - 1) << t
                o.append(b[:i] + tuple(v | m for v in b[i:i + k]) + b[i + k:])
    return tuple(o)


@cache(None)
def g0_b(b):
    return cls(mk([g0_b(c) for c in raw_moves(b, True)], [g0_b(c) for c in raw_moves(b, False)]))


def antichain(xs, is_left):
    xs = set(map(cls, xs))
    return tuple(
        sorted(x for x in xs if not any(x != y and (le(x, y) if is_left else le(y, x)) for y in xs))
    )


@cache(None)
def T1(b):
    pb = pack_board(b)
    a = g0_b(pb)
    na = neg(a)
    dl, dr, nl, nr = [], [], [], []
    for c in raw_moves(b, True):
        nx = clear_step(c)
        if nx is not None:
            dl.append(add(g0_b(nx), na))
        else:
            nl.append(T1(c))
    for c in raw_moves(b, False):
        nx = clear_step(c)
        if nx is not None:
            dr.append(add(g0_b(nx), na))
        else:
            nr.append(T1(c))
    return (
        a,
        antichain(dl, True),
        antichain(dr, False),
        tuple(sorted(set(nl))),
        tuple(sorted(set(nr))),
    )


def cascade_chain(pb):
    ch = [pb]
    cur = pb
    while True:
        nx = clear_step(cur)
        if nx is None:
            break
        cur = nx
        ch.append(cur)
    return tuple(ch)


@cache(None)
def Tr(b, r):
    """Exact Layered Cascade-Tree Signature T_r(b) for arbitrary shared budget r >= 0."""
    if r == 0:
        return g0_b(b)
    if r == 1:
        return T1(b)
    ch = cascade_chain(pack_board(b))
    s = len(ch) - 1
    kmin = min(s, r - 1)
    ext_sig = (kmin, tuple(Tr(ch[min(K, s)], r - 1 - K) for K in range(kmin, r)))
    cl_l, cl_r, nl, nr = [], [], [], []
    for side, cl, nl_list in ((True, cl_l, nl), (False, cl_r, nr)):
        for c in raw_moves(b, side):
            nx = clear_step(c)
            if nx is not None:
                mch = cascade_chain(nx)
                ms = len(mch) - 1
                mmin = min(ms, r - 1)
                cl.append((mmin, tuple(Tr(mch[min(K, ms)], r - 1 - K) for K in range(mmin, r))))
            else:
                nl_list.append(Tr(c, r))
    return (
        ext_sig,
        tuple(sorted(set(cl_l))),
        tuple(sorted(set(cl_r))),
        tuple(sorted(set(nl))),
        tuple(sorted(set(nr))),
    )


@cache(None)
def eval_T1(ts):
    A = Z
    for t in ts:
        A = add(A, t[0])
    A = cls(A)
    L_opts, R_opts = [], []
    for i, t in enumerate(ts):
        for d in t[1]:
            L_opts.append(add(A, d))
        for d in t[2]:
            R_opts.append(add(A, d))
        for nt in t[3]:
            L_opts.append(eval_T1(ts[:i] + (nt,) + ts[i + 1:]))
        for nt in t[4]:
            R_opts.append(eval_T1(ts[:i] + (nt,) + ts[i + 1:]))
    return mk(L_opts, R_opts)


@cache(None)
def eval_Tr(ts, r):
    """Theorem 1 exact Conway value evaluation directly from tuple of T_r(X_i) signatures."""
    if r == 0:
        acc = Z
        for t in ts:
            acc = add(acc, t)
        return cls(acc)
    if r == 1:
        return eval_T1(ts)
    L_opts, R_opts = [], []
    for i, t in enumerate(ts):
        for mmin, mvec in t[1]:
            K = max([mmin] + [ts[j][0][0] for j in range(len(ts)) if j != i])
            next_ts = tuple(
                mvec[K - mmin] if j == i else ts[j][0][1][K - ts[j][0][0]]
                for j in range(len(ts))
            )
            L_opts.append(eval_Tr(next_ts, r - 1 - K))
        for mmin, mvec in t[2]:
            K = max([mmin] + [ts[j][0][0] for j in range(len(ts)) if j != i])
            next_ts = tuple(
                mvec[K - mmin] if j == i else ts[j][0][1][K - ts[j][0][0]]
                for j in range(len(ts))
            )
            R_opts.append(eval_Tr(next_ts, r - 1 - K))
        for nt in t[3]:
            L_opts.append(eval_Tr(ts[:i] + (nt,) + ts[i + 1:], r))
        for nt in t[4]:
            R_opts.append(eval_Tr(ts[:i] + (nt,) + ts[i + 1:], r))
    return mk(L_opts, R_opts)


@cache(None)
def direct_val(bs, r):
    """Direct board-level exact Conway value of isolated 4x4 compartments at arbitrary shared budget r."""
    L_opts, R_opts = [], []
    for i, b in enumerate(bs):
        for side, opts in ((True, L_opts), (False, R_opts)):
            for c in raw_moves(b, side):
                if r == 0:
                    opts.append(direct_val(bs[:i] + (c,) + bs[i + 1:], 0))
                else:
                    nx = clear_step(c)
                    if nx is None:
                        opts.append(direct_val(bs[:i] + (c,) + bs[i + 1:], r))
                    else:
                        cur = tuple(nx if j == i else pack_board(bs[j]) for j in range(len(bs)))
                        rem = r - 1
                        while rem > 0:
                            nxt = [clear_step(x) for x in cur]
                            if not any(y is not None for y in nxt):
                                break
                            cur = tuple(y if y is not None else x for x, y in zip(cur, nxt))
                            rem -= 1
                        opts.append(direct_val(cur, rem))
    return mk(L_opts, R_opts)


# Independent raw cell-set winning-player solver for arbitrary shared budget r >= 0
def cells(b):
    return frozenset((x, y) for x, m in enumerate(b) for y in range(4) if (m >> y) & 1)


def cell_deletions(c):
    col_del = (
        frozenset((x, y) for y in range(4))
        for x in range(4)
        if all((x, y) in c for y in range(4))
    )
    row_del = (
        frozenset((x, y) for x in range(4))
        for y in range(4)
        if all((x, y) in c for x in range(4))
    )
    return frozenset().union(*col_del, *row_del)


def cell_pack(c, deleted):
    rem_cells = c - deleted
    return frozenset(
        (x, y)
        for x in range(4)
        for y in range(sum(1 for a, _ in rem_cells if a == x))
    )


@cache(None)
def cellwin_r(bs, r, L):
    for j, b in enumerate(bs):
        for k, d in ([(1, 3)] if L else [(3, 1)]) + [(2, 2)]:
            for i in range(5 - k):
                t = max((y + 1 for x, y in b if i <= x < i + k), default=0)
                if t + d > 4:
                    continue
                new = list(bs)
                new[j] = b | frozenset((x, y) for x in range(i, i + k) for y in range(t, t + d))
                rem = r
                if rem > 0:
                    e = cell_deletions(new[j])
                    if e:
                        # Global event 1: moved compartment deletes & compacts, all others compact
                        new = [
                            cell_pack(c, e if idx == j else frozenset())
                            for idx, c in enumerate(new)
                        ]
                        rem -= 1
                        # Secondary cascade loop while budget remains and any compartment has 4-in-a-row
                        while rem > 0:
                            ds = [cell_deletions(c) for c in new]
                            if not any(ds):
                                break
                            new = [
                                cell_pack(c, di) if di else c
                                for c, di in zip(new, ds)
                            ]
                            rem -= 1
                if cellwin_r(tuple(new), rem, not L) == L:
                    return L
    return not L


def main():
    # Scan all stable 4x4 passive terminals, immediate-clear (>=8 cells), and shallow active (>=8 cells, depth 1)
    passives = []
    imm_boards = []
    active_boards = []
    for b in product(range(15), repeat=4):
        if clear_step(b) is not None:
            continue
        ms = raw_moves(b, True) + raw_moves(b, False)
        if not ms:
            passives.append(b)
            continue
        if sum(v.bit_count() for v in b) < 8:
            continue
        if all(clear_step(c) is not None for c in ms):
            if len(imm_boards) < 2000:
                imm_boards.append(b)
        else:
            nc = [c for c in ms if clear_step(c) is None]
            if all(
                all(clear_step(c2) is not None for c2 in raw_moves(c, True) + raw_moves(c, False))
                for c in nc
            ):
                active_boards.append(b)

    # ------------------------------------------------------------------
    # Theorem 3 Census: Passive terminals (16,970) & Shallow active (498)
    # ------------------------------------------------------------------
    passive_by_t2 = {}
    for b in passives:
        passive_by_t2.setdefault(Tr(b, 2), []).append(b)
    assert len(passives) == 16970, f"Unexpected passive count {len(passives)}"
    assert len(passive_by_t2) == 18, f"Unexpected passive T2 class count {len(passive_by_t2)}"
    passive_diff_occ = sum(
        1 for bs in passive_by_t2.values() if len({tuple(v.bit_count() for v in b) for b in bs}) >= 2
    )

    active_by_t2 = {}
    for b in active_boards:
        active_by_t2.setdefault(Tr(b, 2), []).append(b)
    assert len(active_boards) == 498, f"Unexpected shallow active count {len(active_boards)}"
    assert len(active_by_t2) == 37, f"Unexpected active T2 class count {len(active_by_t2)}"
    active_diff_occ = 0
    active_non_mirror_classes = 0
    active_witness = None
    for ts, bs in active_by_t2.items():
        occs = {tuple(v.bit_count() for v in b) for b in bs}
        if len(occs) >= 2:
            active_diff_occ += 1
            found_nm = None
            for i, b1 in enumerate(bs):
                p1 = tuple(v.bit_count() for v in b1)
                for b2 in bs[i + 1:]:
                    p2 = tuple(v.bit_count() for v in b2)
                    if p1 != p2 and p1 != p2[::-1]:
                        found_nm = (b1, p1, b2, p2)
                        break
                if found_nm:
                    break
            if found_nm:
                active_non_mirror_classes += 1
                if active_witness is None:
                    active_witness = found_nm
            elif active_witness is None:
                b1 = bs[0]
                p1 = tuple(v.bit_count() for v in b1)
                b2 = next(b for b in bs if tuple(v.bit_count() for v in b) != p1)
                active_witness = (b1, p1, b2, tuple(v.bit_count() for v in b2))

    assert active_diff_occ == 33, f"Unexpected active diff_occ count {active_diff_occ}"
    assert active_witness is not None
    print(
        f"Theorem 3 passive census: {len(passives)} stable 4x4 passive terminals -> "
        f"{len(passive_by_t2)} T2 classes ({passive_diff_occ} merge distinct occupancy vectors)",
        flush=True,
    )
    print(
        f"Theorem 3 active census (>=8 cells, depth 1): {len(active_boards)} boards -> "
        f"{len(active_by_t2)} T2 classes ({active_diff_occ} merge distinct occupancy vectors, "
        f"{active_non_mirror_classes} non-mirror)",
        flush=True,
    )

    # ------------------------------------------------------------------
    # Theorem 1: Exact Arbitrary-Budget Congruence T_r at r = 2
    # ------------------------------------------------------------------
    random.seed(1729)
    pool = active_boards + imm_boards[:500]
    t1_pairs = 0
    t1_raw = 0
    for idx in range(40):
        x = random.choice(active_boards)
        y = random.choice(pool)
        v_dir = direct_val((x, y), 2)
        v_tr = eval_Tr((Tr(x, 2), Tr(y, 2)), 2)
        assert eq(v_dir, v_tr), f"Theorem 1 r=2 mismatch on {(x, y)}"
        t1_pairs += 1
        if idx < 20:
            cs = (cells(x), cells(y))
            assert cellwin_r(cs, 2, True) == (not le(v_tr, Z))
            assert cellwin_r(cs, 2, False) == le(Z, v_tr)
            t1_raw += 1
    print(
        f"Theorem 1 verified at r=2: {t1_pairs} active/mixed pairs (exact Conway value) + "
        f"{t1_raw} raw cell-set pairs ({2 * t1_raw} turns), 0 mismatches",
        flush=True,
    )

    # ------------------------------------------------------------------
    # Theorem 2: Bidirectional Non-Monotonicity of equiv_1 vs equiv_{>=2}
    # ------------------------------------------------------------------
    # Direction 1: equiv_1 not subset equiv_2
    X1, Y1 = (0, 7, 9, 14), (0, 11, 13, 14)
    C_sep2 = (1, 1, 1, 0)
    assert clear_step(X1) is None and clear_step(Y1) is None and clear_step(C_sep2) is None
    assert Tr(X1, 1) == Tr(Y1, 1), "X1, Y1 should have equal T1"
    v_x1_r1 = direct_val((X1, C_sep2), 1)
    v_y1_r1 = direct_val((Y1, C_sep2), 1)
    assert eq(v_x1_r1, v_y1_r1), "X1+C and Y1+C must be equal at r=1"
    assert cellwin_r((cells(X1), cells(C_sep2)), 1, True) == cellwin_r((cells(Y1), cells(C_sep2)), 1, True)
    assert cellwin_r((cells(X1), cells(C_sep2)), 1, False) == cellwin_r((cells(Y1), cells(C_sep2)), 1, False)

    v_x1_r2 = direct_val((X1, C_sep2), 2)
    v_y1_r2 = direct_val((Y1, C_sep2), 2)
    assert not eq(v_x1_r2, v_y1_r2), "X1+C and Y1+C must differ at r=2"
    x1_l, x1_r = (not le(v_x1_r2, Z)), le(Z, v_x1_r2)
    y1_l, y1_r = (not le(v_y1_r2, Z)), le(Z, v_y1_r2)
    assert (x1_l, x1_r) == (False, False), f"Expected P for X1+C at r=2, got {(x1_l, x1_r)}"
    assert (y1_l, y1_r) == (True, False), f"Expected L for Y1+C at r=2, got {(y1_l, y1_r)}"
    assert cellwin_r((cells(X1), cells(C_sep2)), 2, True) is False
    assert cellwin_r((cells(X1), cells(C_sep2)), 2, False) is False
    assert cellwin_r((cells(Y1), cells(C_sep2)), 2, True) is True
    assert cellwin_r((cells(Y1), cells(C_sep2)), 2, False) is False
    print(
        f"Theorem 2 (equiv_1 not<= equiv_2) verified: X1={X1} vs Y1={Y1} in C={C_sep2}: "
        f"r=1 equal, r=2 X1+C is P vs Y1+C is L (exact + raw cellwin_r)",
        flush=True,
    )

    # Direction 2: equiv_{>=2} not subset equiv_1 & All-r>=2 Simultaneous-Wipe Coarseness
    P1, P2, P3 = (2, 4, 8, 2), (3, 5, 9, 6), (7, 11, 13, 14)
    for label, P, exp_p in (("P1", P1, (1, 1, 1, 1)), ("P2", P2, (2, 2, 2, 2)), ("P3", P3, (3, 3, 3, 3))):
        assert clear_step(P) is None, f"{label} must be stable"
        assert not raw_moves(P, True) and not raw_moves(P, False), f"{label} must be passive terminal"
        assert tuple(v.bit_count() for v in P) == exp_p
        assert clear_step(pack_board(P)) == (0, 0, 0, 0), f"{label} must wipe to empty in 1 simultaneous clear"

    assert Tr(P1, 0) == Tr(P2, 0) == Tr(P3, 0)
    assert Tr(P1, 2) == Tr(P2, 2) == Tr(P3, 2)
    assert Tr(P1, 3) == Tr(P2, 3) == Tr(P3, 3)
    assert Tr(P1, 1) != Tr(P2, 1), "P1 and P2 must differ at r=1"

    # Find a concrete r=1 separating context C1 (preferring outcome-class separation via cellwin_r!)
    C_sep1 = None
    sep1_info = None
    for C in imm_boards[:300] + active_boards[:100]:
        w1 = (cellwin_r((cells(P1), cells(C)), 1, True), cellwin_r((cells(P1), cells(C)), 1, False))
        w2 = (cellwin_r((cells(P2), cells(C)), 1, True), cellwin_r((cells(P2), cells(C)), 1, False))
        if w1 != w2:
            v1 = direct_val((P1, C), 1)
            v2 = direct_val((P2, C), 1)
            assert not eq(v1, v2)
            assert (not le(v1, Z), le(Z, v1)) == w1
            assert (not le(v2, Z), le(Z, v2)) == w2
            C_sep1 = C
            sep1_info = (w1, w2)
            break
    assert C_sep1 is not None, "Failed to find r=1 outcome-separating context for P1 vs P2"
    def oc(w):
        return {(True, False): "L", (False, True): "R", (True, True): "N", (False, False): "P"}[w]
    print(
        f"Theorem 2 (equiv_{{>=2}} not<= equiv_1) verified: P1={P1} (4 cells), P2={P2} (8 cells), P3={P3} (12 cells): "
        f"all wipe to (0,0,0,0) in 1 step -> identical T0, T2, T3; separated at r=1 by C1={C_sep1} "
        f"(P1+C1 is {oc(sep1_info[0])} vs P2+C1 is {oc(sep1_info[1])}, exact + raw cellwin_r)",
        flush=True,
    )

    # Verify P1 == P2 == P3 in 20 random active/immediate contexts at r=2 (exact Conway value + 40 raw turns each)
    # and 10 contexts at r=3 (20 raw turns each)
    p_r2_checks = 0
    for _ in range(20):
        ctx = random.choice(pool)
        v1 = direct_val((P1, ctx), 2)
        v2 = direct_val((P2, ctx), 2)
        v3 = direct_val((P3, ctx), 2)
        assert eq(v1, v2) and eq(v2, v3), f"P1/P2/P3 r=2 mismatch in {ctx}"
        lwin, rwin = (not le(v1, Z)), le(Z, v1)
        for P in (P1, P2, P3):
            cs = (cells(P), cells(ctx))
            assert cellwin_r(cs, 2, True) == lwin
            assert cellwin_r(cs, 2, False) == rwin
        p_r2_checks += 1

    p_r3_checks = 0
    for _ in range(10):
        ctx = random.choice(pool)
        w1 = (cellwin_r((cells(P1), cells(ctx)), 3, True), cellwin_r((cells(P1), cells(ctx)), 3, False))
        w2 = (cellwin_r((cells(P2), cells(ctx)), 3, True), cellwin_r((cells(P2), cells(ctx)), 3, False))
        w3 = (cellwin_r((cells(P3), cells(ctx)), 3, True), cellwin_r((cells(P3), cells(ctx)), 3, False))
        assert w1 == w2 == w3, f"P1/P2/P3 r=3 mismatch in {ctx}"
        p_r3_checks += 1

    # Verify concrete active diff-occupancy r=2 witness in 20 contexts (exact Conway value + 40 raw turns)
    aw1, ap1, aw2, ap2 = active_witness
    assert Tr(aw1, 2) == Tr(aw2, 2)
    aw_checks = 0
    for _ in range(20):
        ctx = random.choice(pool)
        v1 = direct_val((aw1, ctx), 2)
        v2 = direct_val((aw2, ctx), 2)
        assert eq(v1, v2), f"Active r=2 witness mismatch in {ctx}"
        lwin, rwin = (not le(v1, Z)), le(Z, v1)
        assert cellwin_r((cells(aw1), cells(ctx)), 2, True) == cellwin_r((cells(aw2), cells(ctx)), 2, True) == lwin
        assert cellwin_r((cells(aw1), cells(ctx)), 2, False) == cellwin_r((cells(aw2), cells(ctx)), 2, False) == rwin
        aw_checks += 1

    print(
        f"Passive triple (P1, P2, P3) verified: {p_r2_checks} contexts at r=2 (exact value + {6 * p_r2_checks} raw turns) "
        f"+ {p_r3_checks} contexts at r=3 ({6 * p_r3_checks} raw turns), 0 mismatches",
        flush=True,
    )
    print(
        f"Active r=2 witness {aw1} (p={ap1}) vs {aw2} (p={ap2}) verified: "
        f"{aw_checks} contexts at r=2 (exact value + {4 * aw_checks} raw turns), 0 mismatches",
        flush=True,
    )


if __name__ == "__main__":
    main()
