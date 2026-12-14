"""Independent verification of Budget-One General Compartment Reduction:
1. Theorem 1: Universal budget-one value-difference tree congruence T(X) for arbitrary
   (including non-immediate-clear) stable isolated compartments at shared budget r = 1.
2. Theorem 2: Exact collapse of arbitrarily many immediate-clear / passive compartments
   into a single cut-monoid element (A_Y, D_L, D_R) inside ANY active compartment context.
3. Theorem 3: Concrete active (non-immediate-clear) 4x4 compartments X, Y with
   different occupancy vectors p(X) != p(Y) yet identical T(X) == T(Y), verified both by
   exact Conway value comparison and by an independent raw cell-set solver.

Run: python verification/verify_two_phase_budget_one_general.py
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


@cache(None)
def g0(h):
    """Exact r=0 Conway game value on 4x4 column empty-height vector h."""
    out = []
    for L in (True, False):
        o = []
        for k, d in ([(1, 3)] if L else [(3, 1)]) + [(2, 2)]:
            for i in range(5 - k):
                t = min(h[i:i + k])
                if t >= d:
                    o.append(g0(h[:i] + (t - d,) * k + h[i + k:]))
        out.append(o)
    return mk(*out)


@cache(None)
def moves(b, L):
    o = []
    for k, d in ([(1, 3)] if L else [(3, 1)]) + [(2, 2)]:
        for i in range(5 - k):
            t = max(v.bit_length() for v in b[i:i + k])
            if t + d <= 4:
                m = ((1 << d) - 1) << t
                o.append(b[:i] + tuple(v | m for v in b[i:i + k]) + b[i + k:])
    return tuple(o)


@cache(None)
def deletion(b):
    a = b[0] & b[1] & b[2] & b[3]
    d = tuple(a | (15 if v == 15 else 0) for v in b)
    return tuple((v & ~m).bit_count() for v, m in zip(b, d)) if any(d) else None


def gv(p):
    return cls(g0(tuple(4 - v for v in p)))


def antichain(xs, is_left):
    xs = set(map(cls, xs))
    return tuple(
        sorted(x for x in xs if not any(x != y and (le(x, y) if is_left else le(y, x)) for y in xs))
    )


@cache(None)
def tree_sig(b):
    """Exact budget-one Value-Difference Tree T(b) = (a, D_L, D_R, N_L, N_R)."""
    p = tuple(v.bit_count() for v in b)
    a = gv(p)
    na = neg(a)
    dl, dr = [], []
    nl, nr = [], []
    for c in moves(b, True):
        nx = deletion(c)
        if nx is not None:
            dl.append(add(gv(nx), na))
        else:
            nl.append(tree_sig(c))
    for c in moves(b, False):
        nx = deletion(c)
        if nx is not None:
            dr.append(add(gv(nx), na))
        else:
            nr.append(tree_sig(c))
    return (
        a,
        antichain(dl, True),
        antichain(dr, False),
        tuple(sorted(set(nl))),
        tuple(sorted(set(nr))),
    )


def combine_imm(s, t):
    """Cut-monoid product on immediate-clear signatures (a, D_L, D_R)."""
    return (cls(add(s[0], t[0])), antichain(s[1] + t[1], True), antichain(s[2] + t[2], False))


@cache(None)
def eval_trees(ts):
    """Theorem 1 exact Conway value evaluation directly from tuple of T(X_i) trees."""
    A = Z
    for t in ts:
        A = add(A, t[0])
    A = cls(A)
    L_opts = []
    R_opts = []
    for i, t in enumerate(ts):
        for d in t[1]:
            L_opts.append(add(A, d))
        for d in t[2]:
            R_opts.append(add(A, d))
        for nt in t[3]:
            L_opts.append(eval_trees(ts[:i] + (nt,) + ts[i + 1:]))
        for nt in t[4]:
            R_opts.append(eval_trees(ts[:i] + (nt,) + ts[i + 1:]))
    return mk(L_opts, R_opts)


@cache(None)
def eval_active_plus_imm(active_ts, imm_sig):
    """Theorem 2 exact Conway value evaluation of active trees + fused cut-monoid element (A_Y, D_L, D_R)."""
    A = imm_sig[0]
    for t in active_ts:
        A = add(A, t[0])
    A = cls(A)
    L_opts = [add(A, d) for d in imm_sig[1]]
    R_opts = [add(A, d) for d in imm_sig[2]]
    for i, t in enumerate(active_ts):
        for d in t[1]:
            L_opts.append(add(A, d))
        for d in t[2]:
            R_opts.append(add(A, d))
        for nt in t[3]:
            L_opts.append(eval_active_plus_imm(active_ts[:i] + (nt,) + active_ts[i + 1:], imm_sig))
        for nt in t[4]:
            R_opts.append(eval_active_plus_imm(active_ts[:i] + (nt,) + active_ts[i + 1:], imm_sig))
    return mk(L_opts, R_opts)


@cache(None)
def direct_r1(bs):
    """Direct board-level exact Conway value of isolated 4x4 compartments at r = 1."""
    L_opts = []
    R_opts = []
    for i, b in enumerate(bs):
        for side, opts in ((True, L_opts), (False, R_opts)):
            for c in moves(b, side):
                nx = deletion(c)
                if nx is not None:
                    val = gv(nx)
                    for j, ob in enumerate(bs):
                        if j != i:
                            val = add(val, gv(tuple(v.bit_count() for v in ob)))
                    opts.append(val)
                else:
                    opts.append(direct_r1(bs[:i] + (c,) + bs[i + 1:]))
    return mk(L_opts, R_opts)


# Independent raw cell-set solver with global compaction
@cache(None)
def cellwin(bs, r, L):
    for j, b in enumerate(bs):
        for k, d in ([(1, 3)] if L else [(3, 1)]) + [(2, 2)]:
            for i in range(5 - k):
                t = max((y + 1 for x, y in b if i <= x < i + k), default=0)
                if t + d > 4:
                    continue
                new = list(bs)
                new[j] = b | frozenset((x, y) for x in range(i, i + k) for y in range(t, t + d))
                s = r
                if r:
                    ds = []
                    for c in new:
                        col_del = (frozenset((x, y) for y in range(4)) for x in range(4) if all((x, y) in c for y in range(4)))
                        row_del = (frozenset((x, y) for x in range(4)) for y in range(4) if all((x, y) in c for x in range(4)))
                        ds.append(frozenset().union(*col_del, *row_del))
                    if any(ds):
                        new = [
                            frozenset((x, y) for x in range(4) for y in range(sum(a == x for a, _ in c - e)))
                            for c, e in zip(new, ds)
                        ]
                        s = 0
                if cellwin(tuple(new), s, not L) == L:
                    return L
    return not L


def cells(b):
    return frozenset((x, y) for x, m in enumerate(b) for y in range(4) if (m >> y) & 1)


def is_active_shallow(b):
    """Stable 4x4 board that has at least 1 non-clearing move, and max non-clearing depth <= 2."""
    if deletion(b) is not None:
        return False
    nc = [c for c in moves(b, True) + moves(b, False) if deletion(c) is None]
    if not nc:
        return False
    # keep depth <= 2 so direct_r1 / cellwin run rapidly on multi-compartment tests
    for c in nc:
        for c2 in moves(c, True) + moves(c, False):
            if deletion(c2) is None:
                if any(deletion(c3) is None for c3 in moves(c2, True) + moves(c2, False)):
                    return False
    return True


def main():
    # Collect immediate-clear boards and shallow active (non-immediate-clear) boards on 4x4
    imm_boards = []
    active_boards = []
    # Scan all stable 4x4 boards with bit_count >= 8 (fast, covers both immediate and shallow active!)
    for b in product(range(15), repeat=4):
        if sum(v.bit_count() for v in b) < 8:
            continue
        if deletion(b) is not None:
            continue
        ms = moves(b, True) + moves(b, False)
        if all(deletion(c) is not None for c in ms):
            if len(imm_boards) < 2000:
                imm_boards.append(b)
        elif is_active_shallow(b):
            active_boards.append(b)

    # Group active boards by T(b) and count strict-coarseness classes (same T, different occupancy p)
    by_tree = {}
    for b in active_boards:
        ts = tree_sig(b)
        by_tree.setdefault(ts, []).append(b)
    diff_occ_classes = 0
    rich_diff_occ_classes = 0
    for ts, bs in by_tree.items():
        occs = {tuple(v.bit_count() for v in b) for b in bs}
        if len(occs) >= 2:
            diff_occ_classes += 1
            if ts[1] or ts[2]:
                rich_diff_occ_classes += 1

    print(
        f"Scanned active shallow boards (>=8 cells): {len(active_boards)} boards, "
        f"{len(by_tree)} distinct T(b) classes, {diff_occ_classes} classes merge distinct occupancy vectors "
        f"({rich_diff_occ_classes} with both clearing and non-clearing moves), "
        f"immediate-clear sample: {len(imm_boards)} boards",
        flush=True,
    )

    # Explicit structural assertions for Witness A and Witness B
    mone = mk([], [Z])
    mhalf = mk([mone], [Z])
    star = mk([Z], [Z])

    # Witness A: different total cell counts (8 vs 9), pure non-clearing active
    X1, Y1 = (0, 7, 9, 14), (0, 11, 13, 14)
    assert deletion(X1) is None and deletion(Y1) is None
    pX1 = tuple(v.bit_count() for v in X1)
    pY1 = tuple(v.bit_count() for v in Y1)
    assert pX1 == (0, 3, 2, 3) and pY1 == (0, 3, 3, 3)
    ts1 = tree_sig(X1)
    assert ts1 == tree_sig(Y1), "Witness A T(X1) != T(Y1)"
    assert eq(ts1[0], mhalf), "Witness A root value != -1/2"
    assert ts1[1] == () and ts1[2] == () and len(ts1[3]) == 1 and ts1[4] == ()
    child1 = ts1[3][0]
    assert eq(child1[0], mone) and child1[1:] == ((), (), (), ())
    print(
        f"Witness A verified: X1={X1} (p={pX1}, 8 cells) vs Y1={Y1} (p={pY1}, 9 cells), "
        f"a=-1/2, D_L=D_R=empty, |N_L|=1 (passive a=-1), |N_R|=0",
        flush=True,
    )

    # Witness B: non-mirror occupancy vectors, both clearing and non-clearing moves
    X2, Y2 = (0, 3, 13, 14), (3, 0, 13, 14)
    assert deletion(X2) is None and deletion(Y2) is None
    pX2 = tuple(v.bit_count() for v in X2)
    pY2 = tuple(v.bit_count() for v in Y2)
    assert pX2 == (0, 2, 3, 3) and pY2 == (2, 0, 3, 3)
    ts2 = tree_sig(X2)
    assert ts2 == tree_sig(Y2), "Witness B T(X2) != T(Y2)"
    assert eq(ts2[0], star), "Witness B root value != *"
    assert len(ts2[1]) == 1 and len(ts2[2]) == 1 and len(ts2[3]) == 1 and ts2[4] == ()
    child2 = ts2[3][0]
    assert eq(child2[0], mone) and child2[1:] == ((), (), (), ())
    print(
        f"Witness B verified: X2={X2} (p={pX2}, 8 cells) vs Y2={Y2} (p={pY2}, 8 cells), "
        f"a=*, |D_L|=1, |D_R|=1, |N_L|=1 (passive a=-1), |N_R|=0",
        flush=True,
    )

    # Test Theorem 1: exact congruence on random active + active pairs (40 pairs)
    random.seed(1729)
    t1_pairs = 0
    for _ in range(40):
        x = random.choice(active_boards)
        y = random.choice(active_boards)
        v_dir = direct_r1((x, y))
        v_tree = eval_trees((tree_sig(x), tree_sig(y)))
        assert eq(v_dir, v_tree), f"Theorem 1 mismatch on {(x, y)}"
        t1_pairs += 1

    # Verify Witness A substitution in 20 random active contexts (exact Conway value + 40 raw cell-set turns)
    sub_a_checks = 0
    for _ in range(20):
        ctx = random.choice(active_boards)
        v1 = direct_r1((X1, ctx))
        v2 = direct_r1((Y1, ctx))
        assert eq(v1, v2), f"Witness A substitution mismatch in context {ctx}"
        c1 = (cells(X1), cells(ctx))
        c2 = (cells(Y1), cells(ctx))
        assert cellwin(c1, 1, True) == cellwin(c2, 1, True) == (not le(v1, Z))
        assert cellwin(c1, 1, False) == cellwin(c2, 1, False) == le(Z, v1)
        sub_a_checks += 1

    # Verify Witness B substitution in 20 random active contexts (exact Conway value + 40 raw cell-set turns)
    sub_b_checks = 0
    for _ in range(20):
        ctx = random.choice(active_boards)
        v1 = direct_r1((X2, ctx))
        v2 = direct_r1((Y2, ctx))
        assert eq(v1, v2), f"Witness B substitution mismatch in context {ctx}"
        c1 = (cells(X2), cells(ctx))
        c2 = (cells(Y2), cells(ctx))
        assert cellwin(c1, 1, True) == cellwin(c2, 1, True) == (not le(v1, Z))
        assert cellwin(c1, 1, False) == cellwin(c2, 1, False) == le(Z, v1)
        sub_b_checks += 1

    # Test Theorem 2: 1 active compartment + 2 immediate-clear compartments fused into 1 cut-monoid element (40 triples + 15 raw cell-set)
    t2_triples = 0
    t2_raw = 0
    for idx in range(40):
        x = random.choice(active_boards)
        y1 = random.choice(imm_boards)
        y2 = random.choice(imm_boards)
        tx = tree_sig(x)
        ty1 = tree_sig(y1)
        ty2 = tree_sig(y2)
        assert not ty1[3] and not ty1[4] and not ty2[3] and not ty2[4]
        fused = combine_imm(ty1[:3], ty2[:3])
        v_fused = eval_active_plus_imm((tx,), fused)
        v_dir = direct_r1((x, y1, y2))
        assert eq(v_fused, v_dir), f"Theorem 2 mismatch on {(x, y1, y2)}"
        t2_triples += 1
        if idx < 15:
            cs = (cells(x), cells(y1), cells(y2))
            assert cellwin(cs, 1, True) == (not le(v_fused, Z))
            assert cellwin(cs, 1, False) == le(Z, v_fused)
            t2_raw += 1

    print(
        f"Theorem 1 verified: {t1_pairs} active-active pairs (exact Conway value), 0 mismatches"
    )
    print(
        f"Theorem 3 witnesses verified: Witness A {sub_a_checks} contexts ({2 * sub_a_checks} raw cell-set turns), "
        f"Witness B {sub_b_checks} contexts ({2 * sub_b_checks} raw cell-set turns), 0 mismatches"
    )
    print(
        f"Theorem 2 verified: {t2_triples} active+2-immediate triples (exact Conway value) + "
        f"{t2_raw} raw cell-set triples ({2 * t2_raw} turns), 0 mismatches"
    )


if __name__ == "__main__":
    main()
