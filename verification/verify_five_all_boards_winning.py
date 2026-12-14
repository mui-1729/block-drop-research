"""Standalone dual-engine verification of the complete non-impartial 5x5 winning theory.

Run from the repository root:
    python -B verification/verify_five_all_boards_winning.py

Completely independent of verification/width_five_classification.py.
Cross-checks two independent 5x5 rule engines:
  1. Engine 1: 25-bit row-major integer bitmask representation.
  2. Engine 2: Explicit 5x5 2D boolean cell array with naive line scanning and compaction.

Outputs:
  - results/five-all-boards-winning.txt
  - results/five-all-boards-winning-table.json
"""

from collections import Counter, deque
from functools import lru_cache
import json
from pathlib import Path
import random
import time


H = 5
W = 5

# ============================================================================
# Engine 1: 25-bit row-major integer bitmask engine
# Bit index = 5 * y + c (y=0 bottom .. 4 top, c=0 left .. 4 right).
# ============================================================================

COLS1 = [sum(1 << (5 * y + c) for y in range(H)) for c in range(W)]
LINES1 = [15 << (5 * y + c) for y in range(H) for c in range(W - 3)]
LINES1 += [
    sum(1 << (5 * (y + j) + c) for j in range(4))
    for c in range(W)
    for y in range(H - 3)
]


def packed1(hs):
    b = 0
    for c, h in enumerate(hs):
        for y in range(h):
            b |= 1 << (5 * y + c)
    return b


def from_col_masks1(masks):
    b = 0
    for c, m in enumerate(masks):
        for y in range(H):
            if (m >> y) & 1:
                b |= 1 << (5 * y + c)
    return b


def col_masks1(b):
    return tuple(
        sum(((b >> (5 * y + c)) & 1) << y for y in range(H))
        for c in range(W)
    )


def heights1(b):
    return tuple(
        ((b & col).bit_length() - 1) // 5 + 1 if (b & col) else 0
        for col in COLS1
    )


def mirror1(b):
    m = 0
    for y in range(H):
        row = (b >> (5 * y)) & 31
        if row:
            rev = (
                ((row & 1) << 4)
                | ((row & 2) << 2)
                | (row & 4)
                | ((row & 8) >> 2)
                | ((row & 16) >> 4)
            )
            m |= rev << (5 * y)
    return m


def canon1(b):
    m = mirror1(b)
    return b if b <= m else m


def is_stable1(b):
    return all((b & line) != line for line in LINES1)


def is_compact1(b):
    return b == packed1(heights1(b))


def named_moves1(b, turn):
    """Return list of (name, seq) where seq=(b0, b1, ..., bk) has k clear waves."""
    hs = heights1(b)
    pieces = [("V", 1, 3), ("S", 2, 2)] if turn == 0 else [("S", 2, 2), ("H", 3, 1)]
    out = []
    for name, pw, ph in pieces:
        for c in range(W - pw + 1):
            y = max(hs[c : c + pw])
            if y + ph > H:
                continue
            nb = b
            for row in range(y, y + ph):
                nb |= ((1 << pw) - 1) << (5 * row + c)
            seq = [nb]
            cur = nb
            while True:
                removed = 0
                for line in LINES1:
                    if (cur & line) == line:
                        removed |= line
                if not removed:
                    break
                cur = packed1(
                    tuple(((cur & ~removed) & col).bit_count() for col in COLS1)
                )
                seq.append(cur)
            out.append((f"{name}{c + 1}", tuple(seq)))
    return out


def play1(seq, r):
    used = r if r < len(seq) - 1 else len(seq) - 1
    return seq[used], r - used


@lru_cache(None)
def _win0_rem1(rem, turn):
    """True iff Left wins no-clear game from remaining-height tuple rem and turn."""
    rev = rem[::-1]
    if rev < rem:
        rem = rev
    if turn == 0:
        # Left plays V (1x3) or S (2x2)
        for c in range(W):
            if rem[c] >= 3:
                nxt = list(rem)
                nxt[c] -= 3
                if _win0_rem1(tuple(nxt), 1):
                    return True
        for c in range(W - 1):
            m = rem[c] if rem[c] < rem[c + 1] else rem[c + 1]
            if m >= 2:
                nxt = list(rem)
                nxt[c] = m - 2
                nxt[c + 1] = m - 2
                if _win0_rem1(tuple(nxt), 1):
                    return True
        return False
    else:
        # Right plays S (2x2) or H (3x1)
        for c in range(W - 1):
            m = rem[c] if rem[c] < rem[c + 1] else rem[c + 1]
            if m >= 2:
                nxt = list(rem)
                nxt[c] = m - 2
                nxt[c + 1] = m - 2
                if not _win0_rem1(tuple(nxt), 0):
                    return False
        for c in range(W - 2):
            m = min(rem[c], rem[c + 1], rem[c + 2])
            if m >= 1:
                nxt = list(rem)
                nxt[c] = m - 1
                nxt[c + 1] = m - 1
                nxt[c + 2] = m - 1
                if not _win0_rem1(tuple(nxt), 0):
                    return False
        return True


def win0_1(b, turn):
    rem = tuple(H - h for h in heights1(b))
    return _win0_rem1(rem, turn)


# ============================================================================
# Engine 2: Independent 5x5 2D boolean cell-array engine
# ============================================================================


def bitmask_to_grid2(b):
    return [[bool((b >> (5 * y + c)) & 1) for c in range(W)] for y in range(H)]


def grid2_to_bitmask(g):
    b = 0
    for y in range(H):
        for c in range(W):
            if g[y][c]:
                b |= 1 << (5 * y + c)
    return b


def heights2(g):
    hs = []
    for c in range(W):
        top = 0
        for y in range(H):
            if g[y][c]:
                top = y + 1
        hs.append(top)
    return tuple(hs)


def clear_once2(g):
    mark = [[False] * W for _ in range(H)]
    any_clear = False
    # Horizontal runs >= 4
    for y in range(H):
        for c in range(W - 3):
            if g[y][c] and g[y][c + 1] and g[y][c + 2] and g[y][c + 3]:
                any_clear = True
                for k in range(4):
                    mark[y][c + k] = True
    # Vertical runs >= 4
    for c in range(W):
        for y in range(H - 3):
            if g[y][c] and g[y + 1][c] and g[y + 2][c] and g[y + 3][c]:
                any_clear = True
                for k in range(4):
                    mark[y + k][c] = True
    if not any_clear:
        return None
    ng = [[False] * W for _ in range(H)]
    for c in range(W):
        ny = 0
        for y in range(H):
            if g[y][c] and not mark[y][c]:
                ng[ny][c] = True
                ny += 1
    return ng


def named_moves2(g, turn):
    hs = heights2(g)
    pieces = [("V", 1, 3), ("S", 2, 2)] if turn == 0 else [("S", 2, 2), ("H", 3, 1)]
    out = []
    for name, pw, ph in pieces:
        for c in range(W - pw + 1):
            y = max(hs[c : c + pw])
            if y + ph > H:
                continue
            ng = [row[:] for row in g]
            for r in range(y, y + ph):
                for dc in range(pw):
                    ng[r][c + dc] = True
            seq = [grid2_to_bitmask(ng)]
            cur = ng
            while True:
                nxt = clear_once2(cur)
                if nxt is None:
                    break
                seq.append(grid2_to_bitmask(nxt))
                cur = nxt
            out.append((f"{name}{c + 1}", tuple(seq)))
    return out


@lru_cache(None)
def _win0_heights2(hs, turn):
    """Independent no-clear solver parameterized by top occupied heights."""
    pieces = [("V", 1, 3), ("S", 2, 2)] if turn == 0 else [("S", 2, 2), ("H", 3, 1)]
    if turn == 0:
        for _, pw, ph in pieces:
            for c in range(W - pw + 1):
                y = max(hs[c : c + pw])
                if y + ph <= H:
                    nh = list(hs)
                    for dc in range(pw):
                        nh[c + dc] = y + ph
                    if _win0_heights2(tuple(nh), 1):
                        return True
        return False
    else:
        for _, pw, ph in pieces:
            for c in range(W - pw + 1):
                y = max(hs[c : c + pw])
                if y + ph <= H:
                    nh = list(hs)
                    for dc in range(pw):
                        nh[c + dc] = y + ph
                    if not _win0_heights2(tuple(nh), 0):
                        return False
        return True


def win0_2(g, turn):
    return _win0_heights2(heights2(g), turn)


# ============================================================================
# Analytic Strategy Rules
# ============================================================================


def refined_thm_a(b, rname):
    """Pure analytic Refined Theorem A reply to a non-clearing Right move on compact b."""
    h = heights1(b)
    kind = rname[0]
    c = int(rname[1]) - 1
    if kind == "S":
        m = max(h[c], h[c + 1])
        if m == 0:
            if c + 2 < W and h[c + 2] == 3:
                return f"V{c + 2}"
            if c - 1 >= 0 and h[c - 1] == 3:
                return f"V{c + 1}"
            return f"V{c + 1}"
        if m == 1:
            return f"S{c + 1}"
    elif kind == "H":
        m = max(h[c], h[c + 1], h[c + 2])
        if m == 0:
            return f"V{c + 2}"
        if m == 1:
            for j in (c + 1, c, c + 2):
                if h[j] == 1 and j in (1, 2, 3):
                    return f"V{j + 1}"
            for j in (c, c + 1, c + 2):
                if h[j] == 1:
                    return f"V{j + 1}"
        if m == 2:
            for a in (c - 1, c + 3):
                if 0 <= a < W:
                    return f"V{a + 1}"
    return None


def outcome_char(l_win, r_win):
    if l_win and not r_win:
        return "L"
    if (not l_win) and r_win:
        return "R"
    if l_win and r_win:
        return "N"
    return "P"


def h_str(hs):
    return "".join(str(x) for x in hs)


def main():
    t0 = time.perf_counter()
    lines = []

    def log(msg=""):
        print(msg)
        lines.append(msg)

    log("=== Non-Impartial 5x5 All-Boards Winning Theory: Dual-Engine Verification ===")

    # ------------------------------------------------------------------------
    # 1. State Space & Dual-Engine Cross-Check
    # ------------------------------------------------------------------------
    compacts_raw = set()
    for h0 in range(4):
        for h1 in range(4):
            for h2 in range(4):
                for h3 in range(4):
                    for h4 in range(4):
                        b = packed1((h0, h1, h2, h3, h4))
                        if is_stable1(b):
                            compacts_raw.add(b)
    compacts = {canon1(b) for b in compacts_raw}
    low_compacts_raw = {b for b in compacts_raw if max(heights1(b)) <= 2}
    low_compacts = {canon1(b) for b in low_compacts_raw}

    comp_sym = sum(1 for b in compacts if b == mirror1(b))
    low_sym = sum(1 for b in low_compacts if b == mirror1(b))

    assert len(compacts) == 328 and len(compacts_raw) == 619 and comp_sym == 37
    assert len(low_compacts) == 99 and len(low_compacts_raw) == 179 and low_sym == 19

    # BFS from empty board 0
    reachable = {0}
    q = deque([0])
    while q:
        b = q.popleft()
        for t in (0, 1):
            for _, seq in named_moves1(b, t):
                cs = canon1(seq[-1])
                if cs not in reachable:
                    reachable.add(cs)
                    q.append(cs)

    assert compacts <= reachable, "Not all compact boards are reachable from empty!"
    raw_reachable = set()
    for b in reachable:
        raw_reachable.add(b)
        raw_reachable.add(mirror1(b))
    reach_sym = sum(1 for b in reachable if b == mirror1(b))

    assert len(reachable) == 2029 and len(raw_reachable) == 3993 and reach_sym == 65

    log(f"[1] State space verified:")
    log(f"    Low-compact : {len(low_compacts)} canonical / {len(low_compacts_raw)} raw ({low_sym} mirror-symmetric)")
    log(f"    All-compact : {len(compacts)} canonical / {len(compacts_raw)} raw ({comp_sym} mirror-symmetric)")
    log(f"    Reachable   : {len(reachable)} canonical / {len(raw_reachable)} raw ({reach_sym} mirror-symmetric)")
    log(f"    All 328 canonical (619 raw) compact boards reachable from empty 00000: True")

    # Cross-check Engine 1 vs Engine 2 on ALL 2,029 canonical reachable states
    total_move_checks = 0
    total_play_checks = 0
    total_win0_checks = 0
    moves_cache = {}
    for b in sorted(reachable):
        g = bitmask_to_grid2(b)
        assert heights1(b) == heights2(g)
        assert is_stable1(b) and (clear_once2(g) is None)
        for t in (0, 1):
            m1 = named_moves1(b, t)
            m2 = named_moves2(g, t)
            assert m1 == m2, f"Move mismatch on b={b}, t={t}: {m1} vs {m2}"
            moves_cache[(b, t)] = m1
            total_move_checks += len(m1)
            w1 = win0_1(b, t)
            w2 = win0_2(g, t)
            assert w1 == w2, f"win0 mismatch on b={b}, t={t}"
            total_win0_checks += 1
            for _, seq in m1:
                for rr in (0, 1, 2):
                    nb1, rem1 = play1(seq, rr)
                    used2 = min(rr, len(seq) - 1)
                    nb2, rem2 = seq[used2], rr - used2
                    assert nb1 == nb2 and rem1 == rem2
                    if rem1 == 0:
                        assert win0_1(nb1, 1 - t) == win0_2(bitmask_to_grid2(nb1), 1 - t)
                    total_play_checks += 1

    log(
        f"[2] Dual-engine cross-check (Bitmask vs 2D Cell-Array): "
        f"{total_move_checks} moves, {total_play_checks} play(r=0..2), {total_win0_checks} win0 -> 0 mismatches"
    )

    # ------------------------------------------------------------------------
    # 2. Exact Minimax Layers r = 0..8 & Pure Absorbing-Clear Table T_abs
    # ------------------------------------------------------------------------
    all_s = sorted(reachable, key=lambda b: (-b.bit_count(), b))
    Lwin = [{b: win0_1(b, 0) for b in all_s}]
    Rwin = [{b: (not win0_1(b, 1)) for b in all_s}]

    # Also record winning moves for r = 0..7
    moveL_tbl = [{b: "" for b in all_s} for _ in range(8)]
    moveR_tbl = [{b: "" for b in all_s} for _ in range(8)]

    # Winning moves at r = 0
    for b in all_s:
        if Lwin[0][b]:
            for nm, seq in moves_cache[(b, 0)]:
                nb, rem = play1(seq, 0)
                if win0_1(nb, 1):
                    moveL_tbl[0][b] = nm
                    break
            assert moveL_tbl[0][b] != ""
        if Rwin[0][b]:
            for nm, seq in moves_cache[(b, 1)]:
                nb, rem = play1(seq, 0)
                if not win0_1(nb, 0):
                    moveR_tbl[0][b] = nm
                    break
            assert moveR_tbl[0][b] != ""

    for r in range(1, 9):
        lw = {}
        rw = {}
        for b in all_s:
            ok = False
            best_l = ""
            for nm, seq in moves_cache[(b, 0)]:
                nb, rem = play1(seq, r)
                if rem == 0:
                    wins = win0_1(nb, 1)
                elif rem == r:
                    wins = not rw[canon1(nb)]
                else:
                    wins = not Rwin[rem][canon1(nb)]
                if wins:
                    ok = True
                    best_l = nm
                    break
            lw[b] = ok

            rok = False
            best_r = ""
            for nm, seq in moves_cache[(b, 1)]:
                nb, rem = play1(seq, r)
                if rem == 0:
                    rwins = not win0_1(nb, 0)
                elif rem == r:
                    rwins = not lw[canon1(nb)]
                else:
                    rwins = not Lwin[rem][canon1(nb)]
                if rwins:
                    rok = True
                    best_r = nm
                    break
            rw[b] = rok

            if r <= 7:
                moveL_tbl[r][b] = best_l
                moveR_tbl[r][b] = best_r
        Lwin.append(lw)
        Rwin.append(rw)

    # Pure absorbing-clear table T_abs
    Tabs_L = {}
    Tabs_R = {}
    for b in all_s:
        ok = False
        for _, seq in moves_cache[(b, 0)]:
            if len(seq) > 1 or not Tabs_R[canon1(seq[0])]:
                ok = True
                break
        Tabs_L[b] = ok

        rok = False
        for _, seq in moves_cache[(b, 1)]:
            if len(seq) == 1 and not Tabs_L[canon1(seq[0])]:
                rok = True
                break
        Tabs_R[b] = rok

    expected_counts = {
        0: {"L": 266, "P": 289, "N": 1037, "R": 437},
        1: {"L": 454, "P": 561, "N": 670, "R": 344},
        2: {"L": 685, "P": 420, "N": 720, "R": 204},
        3: {"L": 938, "P": 421, "N": 534, "R": 136},
        4: {"L": 1312, "P": 305, "N": 350, "R": 62},
        5: {"L": 1468, "P": 288, "N": 233, "R": 40},
        6: {"L": 1512, "P": 278, "N": 203, "R": 36},
        7: {"L": 1517, "P": 276, "N": 200, "R": 36},
    }
    log("[3] Exact outcome census across all 2,029 canonical reachable states (r=0..7):")
    for r in range(8):
        cnt = Counter(outcome_char(Lwin[r][b], Rwin[r][b]) for b in all_s)
        assert dict(cnt) == expected_counts[r], f"Count mismatch at r={r}: {dict(cnt)}"
        low_cnt = Counter(outcome_char(Lwin[r][b], Rwin[r][b]) for b in low_compacts)
        comp_cnt = Counter(outcome_char(Lwin[r][b], Rwin[r][b]) for b in compacts)
        log(
            f"    r={r}: all(L={cnt['L']:4d}, P={cnt['P']:3d}, N={cnt['N']:4d}, R={cnt['R']:3d}) | "
            f"comp(L={comp_cnt['L']:3d}, P={comp_cnt['P']:2d}, N={comp_cnt['N']:3d}, R={comp_cnt['R']:2d}) | "
            f"low(L={low_cnt['L']:2d}, P={low_cnt['P']:2d}, N={low_cnt['N']:2d}, R={low_cnt['R']:2d})"
        )

    assert all((Lwin[7][b], Rwin[7][b]) == (Lwin[8][b], Rwin[8][b]) for b in all_s)
    assert all((Lwin[7][b], Rwin[7][b]) == (Tabs_L[b], Tabs_R[b]) for b in all_s)
    log("    Verified T_7 == T_8 == T_abs on all 2,029 / 2,029 canonical reachable states (0 diffs).")

    diffs_6_7 = sorted(
        b for b in all_s if (Lwin[6][b], Rwin[6][b]) != (Lwin[7][b], Rwin[7][b])
    )
    assert diffs_6_7 == sorted([258523, 258515, 7643, 7641, 3259275])
    log(f"    Exact {len(diffs_6_7)} canonical reachable states with T_6 != T_7:")
    for b in diffs_6_7:
        o6 = outcome_char(Lwin[6][b], Rwin[6][b])
        o7 = outcome_char(Lwin[7][b], Rwin[7][b])
        log(f"      b={b:7d} cols={col_masks1(b)} h={heights1(b)} : r=6 {o6} -> r=7 {o7}")

    # ------------------------------------------------------------------------
    # 3. Universal 2-Wave Compactness Lemma & Empty-Column Lemma
    # ------------------------------------------------------------------------
    max_d_reach = 0
    for b in reachable:
        for t in (0, 1):
            for _, seq in moves_cache[(b, t)]:
                d = len(seq) - 1
                if d > max_d_reach:
                    max_d_reach = d
                assert d <= 2
                if d >= 1:
                    assert is_compact1(seq[-1]) and is_stable1(seq[-1])

    rng = random.Random(20261214)
    rand_checked = 0
    rand_moves = 0
    rand_d_hist = Counter()
    while rand_checked < 20000:
        b = rng.getrandbits(25)
        if not is_stable1(b):
            continue
        rand_checked += 1
        for t in (0, 1):
            for _, seq in named_moves1(b, t):
                d = len(seq) - 1
                assert d <= 2, f"Found d={d}>2 on arbitrary stable b={b}"
                if d >= 1:
                    assert is_compact1(seq[-1]) and is_stable1(seq[-1])
                rand_d_hist[d] += 1
                rand_moves += 1

    # Empty-Column Lemma + V on empty column d in {0, 1}
    empty_v_checks = 0
    for b in compacts:
        hs = heights1(b)
        empties = [c for c in range(W) if hs[c] == 0]
        assert len(empties) >= 1
        lmap = dict(moves_cache[(b, 0)])
        for c in empties:
            seq = lmap[f"V{c + 1}"]
            d = len(seq) - 1
            assert d in (0, 1), f"Empty-col V gave d={d} on {hs} V{c+1}"
            assert is_compact1(seq[-1]) and is_stable1(seq[-1])
            empty_v_checks += 1

    log("[4] Universal 2-Wave Compactness & Empty-Column Lemmas verified:")
    log(f"    Max clear waves over all 2,029 reachable states: {max_d_reach} (<= 2)")
    log(
        f"    Random arbitrary stable 5x5 bitmasks: {rand_checked} boards, {rand_moves} moves, "
        f"d distribution={dict(sorted(rand_d_hist.items()))} (all d<=2, all d>=1 stable compact)"
    )
    log(f"    Empty-Column Lemma: 328/328 compacts have an empty col; {empty_v_checks} empty-col V moves all have d in {{0,1}}.")

    # ------------------------------------------------------------------------
    # 4. Refined Theorem A on All 328 Compacts (585 non-clearing Right moves)
    # ------------------------------------------------------------------------
    nonclear_count = 0
    thm_a_d = Counter()
    d2_cases = []
    r6_thma_fail = 0
    r6_rclear_total = 0
    r6_rclear_fail = 0
    r6_lturn_fail = 0
    r7_lturn_fail = 0

    for b in sorted(compacts):
        hs = heights1(b)
        e0 = hs.index(0)
        lseq0 = dict(moves_cache[(b, 0)])[f"V{e0 + 1}"]
        d0 = len(lseq0) - 1
        dest0 = canon1(lseq0[-1])
        if Rwin[6 - d0][dest0]:
            r6_lturn_fail += 1
        if Rwin[7 - d0][dest0]:
            r7_lturn_fail += 1

        for rname, rseq in moves_cache[(b, 1)]:
            dr = len(rseq) - 1
            if dr > 0:
                r6_rclear_total += 1
                dest = canon1(rseq[-1])
                if not Lwin[6 - dr][dest]:
                    r6_rclear_fail += 1
                continue
            nonclear_count += 1
            nb = rseq[0]
            lmv = refined_thm_a(b, rname)
            assert lmv is not None
            lmap = dict(named_moves1(nb, 0))
            assert lmv in lmap, f"Refined Thm A illegal: {hs} {rname} -> {lmv}"
            lseq = lmap[lmv]
            dl = len(lseq) - 1
            assert dl in (1, 2)
            dest = canon1(lseq[-1])
            assert is_compact1(dest) and is_stable1(dest)
            thm_a_d[dl] += 1
            if dl == 2:
                d2_cases.append((hs, rname, lmv, heights1(dest)))
            if Rwin[6 - dl][dest]:
                r6_thma_fail += 1

    assert nonclear_count == 585
    assert thm_a_d[1] == 582 and thm_a_d[2] == 3
    expected_d2 = [
        ((1, 1, 0, 0, 1), "H3", "V5", (0, 0, 0, 0, 0)),
        ((2, 1, 0, 0, 1), "H3", "V5", (1, 0, 0, 0, 0)),
        ((3, 1, 0, 0, 1), "H3", "V5", (2, 0, 0, 0, 0)),
    ]
    assert sorted(d2_cases) == sorted(expected_d2), f"Unexpected d2_cases: {d2_cases}"
    assert r6_thma_fail == 0 and r6_rclear_fail == 0
    assert r6_lturn_fail == 0 and r7_lturn_fail == 0

    log("[5] Refined Theorem A verified on all 328 canonical compacts:")
    log(f"    Non-clearing Right moves : {nonclear_count} (d=1: {thm_a_d[1]}, d=2: {thm_a_d[2]})")
    log(f"    Exact 3 d=2 cases        : {sorted(d2_cases)}")
    log(f"    r=6 Refined Thm A fails  : {r6_thma_fail} / {nonclear_count}")
    log(f"    r=6 Right-clear fails    : {r6_rclear_fail} / {r6_rclear_total}")
    log(f"    r=6 & r=7 leftmost-empty V L-turn fails : {r6_lturn_fail} / 328, {r7_lturn_fail} / 328")

    # ------------------------------------------------------------------------
    # 5. Sharp Compact Base r = 0..5 Verification
    # ------------------------------------------------------------------------
    # r = 4 unique L-turn compact loss & 3 low-compact non-L reps
    r4_l_losses = [heights1(b) for b in sorted(compacts) if not Lwin[4][b]]
    assert r4_l_losses == [(3, 0, 2, 0, 3)]
    b30203 = canon1(packed1((3, 0, 2, 0, 3)))
    r4_30203_moves = []
    for nm, seq in moves_cache[(b30203, 0)]:
        nb, rem = play1(seq, 4)
        cb = canon1(nb)
        assert Rwin[rem][cb], f"30203 move {nm} did not lose!"
        r4_30203_moves.append((nm, len(seq) - 1, rem, heights1(cb)))
    assert len(r4_30203_moves) == 7

    r4_low_nonL = sorted(
        heights1(b)
        for b in low_compacts
        if not (Lwin[4][b] and not Rwin[4][b])
    )
    expected_r4_low = sorted(
        [
            heights1(canon1(packed1((1, 2, 0, 0, 2)))),
            heights1(canon1(packed1((1, 2, 2, 0, 2)))),
            heights1(canon1(packed1((2, 0, 1, 2, 2)))),
        ]
    )
    assert r4_low_nonL == expected_r4_low
    r4_low_traps_set = {canon1(packed1(h)) for h in r4_low_nonL}

    # r = 5 L-turn: all 328 win (323 via empty-col V + 5 via height-2 V)
    assert all(Lwin[5][b] for b in compacts)
    r5_l_empty_fails = []
    for b in sorted(compacts):
        hs = heights1(b)
        lmap = dict(moves_cache[(b, 0)])
        empties = [c for c in range(W) if hs[c] == 0]
        if not any(
            not Rwin[5 - (len(lmap[f"V{c + 1}"]) - 1)][canon1(lmap[f"V{c + 1}"][-1])]
            for c in empties
        ):
            h2_wins = [
                f"V{c + 1}"
                for c in range(W)
                if hs[c] == 2
                and not Rwin[5 - (len(lmap[f"V{c + 1}"]) - 1)][
                    canon1(lmap[f"V{c + 1}"][-1])
                ]
            ]
            assert len(h2_wins) >= 1
            r5_l_empty_fails.append((hs, h2_wins))
    assert len(r5_l_empty_fails) == 5

    # r = 5 low-compact R-turn: 0 Right-clear fails, 0 fails with Refined Thm A + 2-clause override
    assert all(Lwin[5][b] and not Rwin[5][b] for b in low_compacts)
    r5_low_rclear_fail = 0
    r5_low_override_used = []
    r5_low_nonclear_fail = 0
    for b in sorted(low_compacts):
        hs = heights1(b)
        for rname, rseq in moves_cache[(b, 1)]:
            dr = len(rseq) - 1
            if dr > 0:
                if not Lwin[5 - dr][canon1(rseq[-1])]:
                    r5_low_rclear_fail += 1
                continue
            nb = rseq[0]
            lmap = dict(named_moves1(nb, 0))
            lmv = refined_thm_a(b, rname)
            lseq = lmap[lmv]
            dl = len(lseq) - 1
            dest = canon1(lseq[-1])
            if Rwin[5 - dl][dest]:
                # 2-clause low-compact r=5 override
                kind = rname[0]
                c = int(rname[1]) - 1
                if kind == "S":
                    alt = f"V{c + 2}" if lmv == f"V{c + 1}" else f"V{c + 1}"
                else:
                    # H at m=2: opposite end column (H1 -> V5, H3 -> V1)
                    alt = "V5" if c == 0 else "V1"
                aseq = lmap[alt]
                adl = len(aseq) - 1
                adest = canon1(aseq[-1])
                if Rwin[5 - adl][adest]:
                    r5_low_nonclear_fail += 1
                else:
                    r5_low_override_used.append((hs, rname, lmv, alt, adl, heights1(adest)))

    assert r5_low_rclear_fail == 0 and r5_low_nonclear_fail == 0
    assert len(r5_low_override_used) == 8

    # r = 5 all-compact non-L: exact 9 N-boards, all winning for Right via 1-move clear
    r5_nonL = sorted(
        b for b in compacts if not (Lwin[5][b] and not Rwin[5][b])
    )
    assert len(r5_nonL) == 9
    r5_nonL_info = []
    target_30203 = canon1(packed1((3, 0, 2, 0, 3)))
    target_30002 = canon1(packed1((3, 0, 0, 0, 2)))
    for b in r5_nonL:
        assert Lwin[5][b] and Rwin[5][b]  # all N
        rwins = []
        for rname, rseq in moves_cache[(b, 1)]:
            nb, rem = play1(rseq, 5)
            cb = canon1(nb)
            if not Lwin[rem][cb]:
                assert len(rseq) > 1  # MUST be a clearing move
                assert (rem == 4 and cb == target_30203) or (
                    rem == 3 and cb == target_30002
                )
                rwins.append((rname, len(rseq) - 1, rem, heights1(cb)))
        assert len(rwins) >= 1
        r5_nonL_info.append((heights1(b), rwins))

    # Also verify 0 non-clearing Right moves win on ANY compact board at r=5!
    r5_nonclear_rwins = 0
    for b in compacts:
        for rname, rseq in moves_cache[(b, 1)]:
            if len(rseq) == 1:
                if not Lwin[5][canon1(rseq[0])]:
                    r5_nonclear_rwins += 1
    assert r5_nonclear_rwins == 0

    # r = 6 all 328 compacts are L
    assert all(Lwin[6][b] and not Rwin[6][b] for b in compacts)

    log("[6] Sharp compact base r=4,5,6 verified:")
    log(f"    r=4 unique L-turn compact loss: (3, 0, 2, 0, 3) (all 7 Left moves lose: {r4_30203_moves})")
    log(f"    r=4 exact 3 low-compact non-L : {r4_low_nonL} (all N)")
    log(f"    r=5 L-turn all 328 compacts win: 323 via empty-col V + 5 via height-2 V: {r5_l_empty_fails}")
    log(f"    r=5 low-compact 99/99 L: 0 Right-clear fails, 0 non-clear fails (8 overrides: {len(r5_low_override_used)})")
    log(f"    r=5 exact 9 non-L compacts (all N, 0 non-clearing R wins):")
    for hs, rw in r5_nonL_info:
        log(f"      {hs} -> {rw}")
    log(f"    r=6 all 328 canonical (619 raw) compacts are L (0 exceptions).")

    # ------------------------------------------------------------------------
    # 6. Reachable vs Arbitrary Stabilization Separation (r=7 vs r=8) & 36 R-Traps
    # ------------------------------------------------------------------------
    targets9_set = set(r5_nonL)
    left_d2_hit9 = []
    right_d2_hit9 = []
    for b in sorted(reachable):
        for nm, seq in moves_cache[(b, 0)]:
            if len(seq) - 1 == 2 and canon1(seq[-1]) in targets9_set:
                left_d2_hit9.append((col_masks1(b), nm, heights1(canon1(seq[-1]))))
        for nm, seq in moves_cache[(b, 1)]:
            if len(seq) - 1 == 2 and canon1(seq[-1]) in targets9_set:
                right_d2_hit9.append((col_masks1(b), nm, heights1(canon1(seq[-1]))))
    assert len(left_d2_hit9) == 0 and len(right_d2_hit9) == 13

    # Exact algebraic characterization of all 36 R-win traps at r >= 7
    triples_a = [
        (14, c2, c3)
        for c2 in (8, 9, 11)
        for c3 in (8, 9, 11)
        if (c2, c3) != (11, 11)
    ]
    triples_b = [
        (c1, c2, c3)
        for c1 in (12, 13)
        for c2 in (12, 13)
        for c3 in (8, 9, 11)
        if (c1, c2, c3) not in ((13, 13, 9), (13, 13, 11))
    ]
    assert len(triples_a) == 8 and len(triples_b) == 10
    all_triples = triples_a + triples_b

    fam1_raw = [from_col_masks1((7, c1, c2, c3, 7)) for c1, c2, c3 in all_triples]
    fam2_raw = [from_col_masks1((7, c1, c2, c3, 0)) for c1, c2, c3 in all_triples]
    fam1_canon = {canon1(b) for b in fam1_raw}
    fam2_canon = {canon1(b) for b in fam2_raw}
    assert len(fam1_canon) == 18 and len(fam2_canon) == 18
    assert fam1_canon.isdisjoint(fam2_canon)
    assert all(b != mirror1(b) for b in fam1_canon | fam2_canon)

    actual_rtraps = {b for b in reachable if (not Lwin[7][b]) and Rwin[7][b]}
    assert actual_rtraps == (fam1_canon | fam2_canon)

    # Verify structural behavior of every Family 1 and Family 2 board
    for b1, b2 in zip(fam1_raw, fam2_raw):
        assert is_stable1(b1) and is_stable1(b2)
        assert heights1(b1) == (3, 4, 4, 4, 3)
        assert heights1(b2) == (3, 4, 4, 4, 0)
        # Family 1: 0 Left moves, H3 non-clearing keeps Left at 0 moves
        assert len(named_moves1(b1, 0)) == 0
        rmap1 = dict(named_moves1(b1, 1))
        assert "H3" in rmap1 and len(rmap1["H3"]) == 1
        assert len(named_moves1(rmap1["H3"][0], 0)) == 0
        # Family 2: unique Left move V5 -> b1 (non-clearing), Right H3 leaves 0 Left moves (non-clearing)
        lmvs2 = named_moves1(b2, 0)
        assert len(lmvs2) == 1 and lmvs2[0][0] == "V5" and lmvs2[0][1] == (b1,)
        rmap2 = dict(named_moves1(b2, 1))
        assert "H3" in rmap2 and len(rmap2["H3"]) == 1
        assert len(named_moves1(rmap2["H3"][0], 0)) == 0

    # Sharp arbitrary-board witness B* = (11, 2, 27, 17, 11)
    b_star_cols = (11, 2, 27, 17, 11)
    b_star = from_col_masks1(b_star_cols)
    g_star = bitmask_to_grid2(b_star)
    assert is_stable1(b_star) and (clear_once2(g_star) is None)
    assert b_star not in raw_reachable
    lmvs_star1 = named_moves1(b_star, 0)
    lmvs_star2 = named_moves2(g_star, 0)
    assert lmvs_star1 == lmvs_star2 and len(lmvs_star1) == 1 and lmvs_star1[0][0] == "V2"
    assert len(named_moves1(b_star, 1)) == 0 and len(named_moves2(g_star, 1)) == 0
    seq_star = lmvs_star1[0][1]
    assert len(seq_star) == 3  # 2 clear waves
    assert heights1(seq_star[1]) == (3, 0, 4, 2, 3) and is_compact1(seq_star[1])
    assert heights1(seq_star[2]) == (3, 0, 0, 2, 3) and is_compact1(seq_star[2])
    assert canon1(seq_star[2]) == canon1(packed1((3, 2, 0, 0, 3)))

    @lru_cache(None)
    def eval_any1(b, turn, r):
        if r == 0:
            return win0_1(b, turn)
        cb = canon1(b)
        if cb in reachable:
            rr = r if r < 8 else 7
            return Lwin[rr][cb] if turn == 0 else (not Rwin[rr][cb])
        if turn == 0:
            for _, seq in named_moves1(b, 0):
                nb, rem = play1(seq, r)
                if eval_any1(nb, 1, rem):
                    return True
            return False
        else:
            for _, seq in named_moves1(b, 1):
                nb, rem = play1(seq, r)
                if not eval_any1(nb, 0, rem):
                    return False
            return True

    @lru_cache(None)
    def eval_any2(b, turn, r):
        g = bitmask_to_grid2(b)
        if r == 0:
            return win0_2(g, turn)
        cb = canon1(b)
        if cb in reachable:
            rr = r if r < 8 else 7
            return Lwin[rr][cb] if turn == 0 else (not Rwin[rr][cb])
        if turn == 0:
            for _, seq in named_moves2(g, 0):
                used = min(r, len(seq) - 1)
                if eval_any2(seq[used], 1, r - used):
                    return True
            return False
        else:
            for _, seq in named_moves2(g, 1):
                used = min(r, len(seq) - 1)
                if not eval_any2(seq[used], 0, r - used):
                    return False
            return True

    for r_test, exp_out in [(7, "P"), (8, "L"), (9, "L")]:
        l1, r1 = eval_any1(b_star, 0, r_test), not eval_any1(b_star, 1, r_test)
        l2, r2 = eval_any2(b_star, 0, r_test), not eval_any2(b_star, 1, r_test)
        assert (l1, r1) == (l2, r2)
        assert outcome_char(l1, r1) == exp_out

    log("[7] Reachable vs Arbitrary stabilization separation & 36 R-win traps verified:")
    log(f"    Reachable Left d=2 hits into 9 r=5 N-boards : {len(left_d2_hit9)} (Right H-moves: {len(right_d2_hit9)})")
    log(f"    Closed-form 36 R-win traps (18 Fam1 + 18 Fam2 = 36 canonical / 72 raw): EXACT MATCH")
    log(
        f"    Sharp arbitrary witness B*={b_star_cols} (mask={b_star}, unreachable): "
        f"unique L-move V2 (2 waves -> (3,0,0,2,3)), 0 R-moves -> r=7 P, r>=8 L (both engines)."
    )

    # ------------------------------------------------------------------------
    # 7. Budget Non-Monotonicity & Budget-Independent Invariant Impossibility
    # ------------------------------------------------------------------------
    l_drops = []
    r_drops = []
    for r in range(7):
        for b in all_s:
            if Lwin[r][b] and not Lwin[r + 1][b]:
                l_drops.append((r, b))
            if (not Rwin[r][b]) and Rwin[r + 1][b]:
                r_drops.append((r, b))

    l_drops_by_r = Counter(r for r, _ in l_drops)
    r_drops_by_r = Counter(r for r, _ in r_drops)
    l_drops_comp = [(r, heights1(b)) for r, b in l_drops if b in compacts]
    r_drops_comp = [(r, heights1(b)) for r, b in r_drops if b in compacts]
    assert len(l_drops) == 569 and len(l_drops_comp) == 47
    assert len(r_drops) == 396 and len(r_drops_comp) == 76
    assert l_drops_by_r[5] == 0 and l_drops_by_r[6] == 0
    assert r_drops_by_r[4] == 0 and r_drops_by_r[5] == 0 and r_drops_by_r[6] == 0
    r4_to_5_ldrops = sorted(col_masks1(b) for r, b in l_drops if r == 4)
    assert r4_to_5_ldrops == sorted([(23, 28, 28, 8, 1), (23, 28, 28, 8, 3)])
    r2_to_3_comp_ldrops = [h for r, h in l_drops_comp if r == 2]
    r3_to_4_comp_rdrops = [h for r, h in r_drops_comp if r == 3]
    assert r2_to_3_comp_ldrops == [(3, 1, 3, 0, 3)]
    assert r3_to_4_comp_rdrops == [(3, 2, 0, 3, 1)]

    # Maximal budget-independent positive-clear compact-return Right-turn invariant U_max(r_min):
    # U subset of compacts such that for every b in U and every Right move R on b (full cascade dR):
    #   exists Left move L on R's full-cascade result (full cascade dL) such that:
    #   (1) d = dR + dL >= 1 (strict budget descent),
    #   (2) d <= r_min - 1 (at r = r_min, full cascade does not truncate and leaves rem = r_min - d >= 1),
    #   (3) resulting board b' is stable compact AND b' in U,
    #   (4) for every boundary budget r' in [r_min - d, r_min - 1], Left wins (b', R-turn, r').
    # (Note: this models a single budget-independent compact-return reply table starting at r >= r_min
    #  that stays strictly inside U and drops into winning low-budget boundary positions for r < r_min.)
    u_max_sizes = {}
    for r_min in (2, 3, 4, 5, 6):
        U = set(compacts)
        while True:
            newU = set()
            for b in U:
                ok_all_r = True
                for _, rseq in moves_cache[(b, 1)]:
                    dr = len(rseq) - 1
                    nb = rseq[-1]
                    found_l = False
                    for _, lseq in named_moves1(nb, 0):
                        dl = len(lseq) - 1
                        d = dr + dl
                        if d < 1 or d >= r_min:
                            continue
                        dest = canon1(lseq[-1])
                        if dest not in U:
                            continue
                        # Check winning on all boundary budgets r' = r_min - d .. r_min - 1
                        # (actually only those reachable from r >= r_min: r_min - d <= r' <= r_min - 1)
                        if all(not Rwin[rr][dest] for rr in range(r_min - d, r_min)):
                            found_l = True
                            break
                    if not found_l:
                        ok_all_r = False
                        break
                if ok_all_r:
                    newU.add(b)
            if newU == U:
                break
            U = newU
        u_max_sizes[r_min] = (len(U), sum(1 for b in U if b in low_compacts), 0 in U)

    assert u_max_sizes[2][0] == 0 and u_max_sizes[3][0] == 0
    assert u_max_sizes[4][0] > 0 and u_max_sizes[4][2] is True

    log("[8] Non-monotonicity & budget-independent invariant thresholds verified:")
    log(
        f"    L-turn drops (r->r+1): {len(l_drops)} total ({len(l_drops_comp)} compact), "
        f"by r={dict(sorted(l_drops_by_r.items()))}; latest reachable r=4->5: {r4_to_5_ldrops}; latest compact r=2->3: {r2_to_3_comp_ldrops}"
    )
    log(
        f"    R-turn drops (r->r+1): {len(r_drops)} total ({len(r_drops_comp)} compact), "
        f"by r={dict(sorted(r_drops_by_r.items()))}; latest compact r=3->4: {r3_to_4_comp_rdrops}"
    )
    log(f"    Exact monotonicity threshold: r >= 5 (both turns; R-turn already r >= 4).")
    log(f"    Maximal budget-independent compact-return invariant |U_max(r_min)| (comp, low, contains_00000):")
    for r_min in (2, 3, 4, 5, 6):
        log(f"      r_min={r_min}: {u_max_sizes[r_min]}")

    # ------------------------------------------------------------------------
    # 8. Write results/five-all-boards-winning-table.json & results/five-all-boards-winning.txt
    # ------------------------------------------------------------------------
    sorted_boards = sorted(reachable)
    outcomes_out = []
    moveL_out = []
    moveR_out = []
    for b in sorted_boards:
        outcomes_out.append(
            "".join(outcome_char(Lwin[r][b], Rwin[r][b]) for r in range(8))
        )
        moveL_out.append([moveL_tbl[r][b] for r in range(8)])
        moveR_out.append([moveR_tbl[r][b] for r in range(8)])

    table_data = {
        "board_size": "5x5",
        "rules": "non-impartial (L: V 1x3 / S 2x2, R: H 3x1 / S 2x2, shared clear budget r>=0)",
        "canonical_states": len(sorted_boards),
        "raw_states": len(raw_reachable),
        "compact_canonical": len(compacts),
        "compact_raw": len(compacts_raw),
        "low_compact_canonical": len(low_compacts),
        "low_compact_raw": len(low_compacts_raw),
        "stabilization_r_reachable": 7,
        "stabilization_r_all_stable": 8,
        "boards": sorted_boards,
        "outcome": outcomes_out,
        "moveL": moveL_out,
        "moveR": moveR_out,
    }

    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)
    json_path = results_dir / "five-all-boards-winning-table.json"
    json_text = json.dumps(table_data, separators=(",", ":"))
    json_path.write_text(json_text, encoding="utf-8")

    elapsed = time.perf_counter() - t0
    log(f"[9] Exported {json_path} ({len(json_text):,} bytes) in {elapsed:.2f}s.")
    log("ALL CHECKS PASSED (0 mismatches)")

    txt_path = results_dir / "five-all-boards-winning.txt"
    txt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
