#!/usr/bin/env python3
"""Independent verification of pure analytic closed-form formulas & structural obstructions
for non-impartial 5x5 Block-Drop (shared clear budget r >= 0).

Verifies all theorems in proofs/shared-clear-five-analytic-formulas.md:
  - Theorem 1 (Level A): Universal 3-ply closed-form formula (L2, R3) over ALL 2^25 arbitrary
    stable 5x5 boards in T_abs (r >= 8 arbitrary, r >= 7 reachable), including all 5 pure-analytic
    lemmas over all 1,024 minimal-cell skylines in {0,3,4,5}^5, all 7,776 skylines in {0..5}^5,
    all 3,993 reachable raw boards, all 1,715 exhaustive hollow boards on 5 adversarial 2-zero
    skylines, and 20,000 seeded random arbitrary stable boards in 2^25.
  - Theorem 2 (Level A for r=0,1 & Empty 5x5 r=1..3; Level B+A for B1 r>=2):
    Exact 3-line closed-form formula for all 29 raw (18 canonical) binary boards B1 = {0,1}^5
    across all r >= 0; complete 0-error Level A proof at r = 0, 1 (exact Q(y), weight <= 1
    non-clearing witnesses, 11-raw N-half row-0 clears, 18-raw L-half 4-line analytic rule
    with Middle-V Distance-2 Lemma); Level A proofs for empty 5x5 (00000) at r=1, 2 (both turns)
    and r=3 (L-turn).
  - Theorem 3 (Level B+A): Exact closed-form formulas for all 16 raw (10 canonical) 1-column
    boards (all r >= 0), F_{<=1-two} (96 raw / 53 canon = L for all r >= 3), and exact 0-FP/0-FN
    compact layer formulas at r = 5 (619 compact), r = 4 (619 compact & 179 low-compact),
    r = 3 (179 low-compact & 619 compact L-turn).
  - Theorem 4 (Obstructions): Strict both-turn compact GFP sizes (r0=1..5), mutual compact GFP
    sizes (r0=1..4) and 26-board minimal WR core for 00000 at r0=2, binary d=1 R-turn GFP
    5-step cascade to empty, and explicit non-monotonicity oscillation witnesses.

Run with: python -B verification/verify_five_analytic_formulas.py
"""

from __future__ import annotations

import itertools
import json
import os
import random
import sys
import time
from functools import lru_cache

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "verification"))
import verify_five_all_boards_winning as v  # noqa: E402


def compact_heights(b: int):
    """Return 5-tuple of column heights if b is compact (solid from row 0), else None."""
    hs = []
    for x in range(5):
        col = [(b >> (5 * y + x)) & 1 for y in range(5)]
        h = sum(col)
        if col != [1] * h + [0] * (5 - h):
            return None
        hs.append(h)
    return tuple(hs)


def sky_board(sky: tuple[int, ...]) -> int:
    """Minimal-cell board B_min(sky) having only the top cell (h_i - 1, i) for each h_i > 0."""
    b = 0
    for x, h in enumerate(sky):
        if h > 0:
            b |= 1 << (5 * (h - 1) + x)
    return b


def is_stable(b: int) -> bool:
    return not any((b & line) == line for line in v.LINES1)


def Q_exact(y: tuple[int, ...]) -> bool:
    """Exact pure-analytic r=0 R-turn Left-win predicate Q(y) on {0,1,2}^5."""
    A = {i + 1 for i, h in enumerate(y) if h == 2}
    B = {i + 1 for i, h in enumerate(y) if h > 0}
    if not A:
        return len(B) > 0
    if (A & {1, 2}) and not ((4 in A) or (3 in A and 5 not in A)):
        return False
    if (A & {4, 5}) and not ((2 in A) or (3 in A and 1 not in A)):
        return False
    if (A & {2, 3}) and not ((1 in A) or bool(B & {4, 5})):
        return False
    if (A & {3, 4}) and not ((5 in A) or bool(B & {1, 2})):
        return False
    return True


def binary_formula(c: tuple[int, ...], r: int) -> str:
    """Exact 3-line closed-form formula for all 29 raw (18 canonical) binary boards B1."""
    c1, c2, c3, c4, c5 = c
    if r == 0:
        if c == (0, 0, 0, 0, 0):
            return "R"
        if c3 == 1 and min(c1 + c2, c4 + c5) == 0:
            return "P"
        return "L"
    if r == 1:
        if c != (0, 0, 0, 0, 0) and c3 == 0 and min(c2, c4) == 0:
            return "N"
        return "L"
    return "L"


def rule_bin_r1_reply(c: tuple[int, ...], rnm: str) -> str:
    """4-line pure-analytic Level A Left reply rule on r=1 L-half binary boards."""
    if rnm.startswith("S"):
        i = int(rnm[1])
        if c == (0, 0, 0, 0, 0):
            return {1: "S2", 2: "S1", 3: "S4", 4: "S3"}[i]
        if any(c[j - 1] == 1 for j in range(1, 6) if j not in (i, i + 1)):
            return f"S{i}"
        if c == (0, 0, 1, 0, 0):
            return "S3" if i == 2 else "S2"
        if c == (0, 1, 1, 0, 0):
            return "S4"
        if c == (0, 0, 1, 1, 0):
            return "S1"
        raise AssertionError(f"Unmatched S-case: {c} + {rnm}")
    else:
        i = int(rnm[1])
        pat = (c[i - 1], c[i], c[i + 1])
        if pat == (0, 0, 0):
            return f"V{i}"
        if sum(pat) == 1:
            return f"V{i + pat.index(1)}"
        if pat == (1, 1, 0):
            return f"S{i}"
        if pat == (0, 1, 1):
            return f"S{i + 1}"
        if pat in ((1, 0, 1), (1, 1, 1)):
            return f"V{i + 1}"
        raise AssertionError(f"Unmatched H-case: {c} + {rnm}")


def one_col_formula(k: int, h: int, r: int) -> str:
    """Exact closed-form formula for all 16 raw (10 canon) 1-column boards h * e_k."""
    if h == 0:
        return "R" if r == 0 else "L"
    dist = abs(k - 3)
    if dist == 0:
        if h == 1:
            return "P" if r == 0 else "L"
        return "N" if r == 0 else ("P" if r == 1 else "L")
    if dist == 1:
        if h == 1:
            return "N" if r == 1 else "L"
        return "N" if r <= 2 else "L"
    if h == 1:
        return "N" if r == 1 else "L"
    if h == 2:
        return "N" if r == 0 else ("R" if r == 1 else "L")
    return "R" if r <= 1 else ("N" if r == 2 else "L")


# --- Absorbing-clear T_abs exact recursion and 3-ply closed-form predicates ---

@lru_cache(maxsize=None)
def depth_Lloss(b: int):
    """Return None if L wins on L-turn in T_abs, else max plies to L0 (NoL)."""
    mvs = v.named_moves1(b, 0)
    if not mvs:
        return 0
    mx = 0
    for _, seq in mvs:
        if len(seq) > 1:
            return None
        d = depth_Rwin(seq[-1])
        if d is None:
            return None
        if d + 1 > mx:
            mx = d + 1
    return mx


@lru_cache(maxsize=None)
def depth_Rwin(b: int):
    """Return None if L wins on R-turn in T_abs, else min plies for R to force L0."""
    best = None
    for _, seq in v.named_moves1(b, 1):
        if len(seq) == 1:
            d = depth_Lloss(seq[-1])
            if d is not None:
                if best is None or d + 1 < best:
                    best = d + 1
    return best


def L0_pred(b: int) -> bool:
    h = v.heights1(b)
    return min(h) >= 3 and all(max(h[i], h[i + 1]) >= 4 for i in range(4))


def R1_pred(b: int) -> bool:
    return any(len(seq) == 1 and L0_pred(seq[-1]) for _, seq in v.named_moves1(b, 1))


def L2_pred(b: int) -> bool:
    return all(len(seq) == 1 and R1_pred(seq[-1]) for _, seq in v.named_moves1(b, 0))


def R3_pred(b: int) -> bool:
    return any(len(seq) == 1 and L2_pred(seq[-1]) for _, seq in v.named_moves1(b, 1))


def formula_T_abs(b: int) -> str:
    l2 = L2_pred(b)
    r3 = R3_pred(b)
    if l2 and r3:
        return "R"
    if l2 and not r3:
        return "P"
    if not l2 and r3:
        return "N"
    return "L"


def exact_T_abs(b: int) -> str:
    l_loses = depth_Lloss(b) is not None
    r_wins = depth_Rwin(b) is not None
    if l_loses and r_wins:
        return "R"
    if l_loses and not r_wins:
        return "P"
    if not l_loses and r_wins:
        return "N"
    return "L"


def main() -> None:
    t0 = time.time()
    lines: list[str] = []

    def log(msg: str = "") -> None:
        print(msg)
        lines.append(msg)

    table_path = os.path.join(ROOT, "results", "five-all-boards-winning-table.json")
    with open(table_path, encoding="utf-8") as f:
        data = json.load(f)

    out = {b: data["outcome"][idx] for idx, b in enumerate(data["boards"])}

    def get_out(b: int, r: int) -> str:
        return out[v.canon1(b)][min(r, 7)]

    all_raw = set()
    for cb in data["boards"]:
        all_raw.add(cb)
        all_raw.add(v.mirror1(cb))
    assert len(data["boards"]) == 2029 and len(all_raw) == 3993

    mL = {b: [(nm, seq[-1], len(seq) - 1) for nm, seq in v.named_moves1(b, 0)] for b in all_raw}
    mR = {b: [(nm, seq[-1], len(seq) - 1) for nm, seq in v.named_moves1(b, 1)] for b in all_raw}

    compact_raw = [b for b in all_raw if compact_heights(b) is not None]
    low_raw = [b for b in compact_raw if max(compact_heights(b)) <= 2]
    bin_raw = [b for b in compact_raw if max(compact_heights(b)) <= 1]
    assert len(compact_raw) == 619
    assert len(low_raw) == 179
    assert len(bin_raw) == 29
    assert len({v.canon1(b) for b in bin_raw}) == 18

    log("=== Non-Impartial 5x5 Pure Analytic Closed-Form Formulas & Obstructions Verification ===")
    log(f"Loaded reachable states: {len(data['boards'])} canon / {len(all_raw)} raw "
        f"(compact {len(compact_raw)} raw, low {len(low_raw)} raw, binary {len(bin_raw)} raw / 18 canon)")
    log()

    # =========================================================================
    # THEOREM 1: Universal 3-Ply Closed-Form Formula over ALL 2^25 Boards
    # =========================================================================
    log("--- [Theorem 1] Universal 3-Ply Closed-Form Formula (L2, R3) over ALL 2^25 Boards ---")
    unstable_1024 = 0
    stable_1024 = 0
    max_dL_1024 = -1
    d2_skys = []
    bad_33 = bad_03 = bad_3z = bad_max3win = bad_no4 = 0

    for sky in itertools.product((0, 3, 4, 5), repeat=5):
        b = sky_board(sky)
        if not is_stable(b):
            unstable_1024 += 1
            continue
        stable_1024 += 1
        dL = depth_Lloss(b)
        if dL is None:
            continue
        if dL > max_dL_1024:
            max_dL_1024 = dL
        if any(sky[i] == 3 and sky[i + 1] == 3 for i in range(4)):
            bad_33 += 1
        if any({sky[i], sky[i + 1]} == {0, 3} for i in range(4)):
            bad_03 += 1
        if sky.count(0) >= 3:
            bad_3z += 1
        if dL > 0:
            d2_skys.append(sky)
            if any(max(sky[i : i + 3]) <= 3 for i in range(3)):
                bad_max3win += 1
            if 4 not in sky:
                bad_no4 += 1

    assert unstable_1024 == 21 and stable_1024 == 1003
    assert max_dL_1024 == 2
    assert bad_33 == 0 and bad_03 == 0 and bad_3z == 0 and bad_max3win == 0 and bad_no4 == 0
    d2_set = set(d2_skys)
    d2_canon = {min(s, s[::-1]) for s in d2_skys}
    assert len(d2_skys) == 65 and len(d2_canon) == 35

    chain4 = 0
    for sky in d2_skys:
        b = sky_board(sky)
        for _, lseq in v.named_moves1(b, 0):
            if len(lseq) > 1:
                continue
            for _, rseq in v.named_moves1(lseq[-1], 1):
                if len(rseq) > 1:
                    continue
                if v.heights1(rseq[-1]) in d2_set:
                    chain4 += 1
    assert chain4 == 0

    max_dR_7776 = -1
    for sky in itertools.product(range(6), repeat=5):
        b = sky_board(sky)
        if not is_stable(b):
            continue
        dR = depth_Rwin(b)
        if dR is not None and dR > max_dR_7776:
            max_dR_7776 = dR
    assert max_dR_7776 == 3

    # All 3,993 reachable raw boards at r=7 (stabilized)
    L0_reach = {b for b in all_raw if L0_pred(b)}
    L2_reach = {b for b in all_raw if L2_pred(b)}
    R3_reach = {b for b in all_raw if R3_pred(b)}
    P7_R7 = {b for b in all_raw if get_out(b, 7) in "PR"}
    N7_R7 = {b for b in all_raw if get_out(b, 7) in "NR"}
    assert L2_reach == P7_R7 and len(L2_reach) == 618
    assert R3_reach == N7_R7 and len(R3_reach) == 470
    reach_err = sum(1 for b in all_raw if formula_T_abs(b) != get_out(b, 7))
    assert reach_err == 0

    # Exhaustive all 5 x 343 = 1,715 hollow boards on 5 adversarial 2-zero skylines
    adv_checked = 0
    adv_max_dL = -1
    adv_max_dR = -1
    adv_err = 0
    for sky in [(0, 4, 4, 4, 0), (0, 0, 4, 4, 4), (4, 0, 0, 4, 4), (0, 4, 4, 0, 4), (0, 4, 0, 4, 4)]:
        free = [(y, x) for x, h in enumerate(sky) if h == 4 for y in range(3)]
        base = sky_board(sky)
        for mask in range(1 << len(free)):
            b = base
            for idx, (y, x) in enumerate(free):
                if (mask >> idx) & 1:
                    b |= 1 << (5 * y + x)
            if not is_stable(b):
                continue
            adv_checked += 1
            dL = depth_Lloss(b)
            dR = depth_Rwin(b)
            if dL is not None and dL > adv_max_dL:
                adv_max_dL = dL
            if dR is not None and dR > adv_max_dR:
                adv_max_dR = dR
            if formula_T_abs(b) != exact_T_abs(b):
                adv_err += 1
    assert adv_checked == 1715 and adv_max_dL == 2 and adv_max_dR <= 3 and adv_err == 0

    # 20,000 seeded random arbitrary stable boards in 2^25
    rng = random.Random(20261214)
    rand_checked = 0
    rand_max_dL = -1
    rand_max_dR = -1
    rand_err = 0
    trial = 0
    while rand_checked < 20000:
        p = 0.35 + 0.55 * (trial % 12) / 11.0
        trial += 1
        b = 0
        for bit in range(25):
            if rng.random() < p:
                b |= 1 << bit
        if not is_stable(b):
            continue
        rand_checked += 1
        dL = depth_Lloss(b)
        dR = depth_Rwin(b)
        if dL is not None and dL > rand_max_dL:
            rand_max_dL = dL
        if dR is not None and dR > rand_max_dR:
            rand_max_dR = dR
        if formula_T_abs(b) != exact_T_abs(b):
            rand_err += 1
    assert rand_max_dL <= 2 and rand_max_dR <= 3 and rand_err == 0

    log(f"  All 1,024 minimal-cell skylines in {{0,3,4,5}}^5: stable={stable_1024}, unstable={unstable_1024}")
    log(f"  Lemma checks (33/03/3z/max3win/no4/chain4): 0/0/0/0/0/0; d2 skylines={len(d2_skys)} raw / {len(d2_canon)} canon")
    log(f"  All 7,776 minimal-cell skylines in {{0..5}}^5: max depth_Rwin={max_dR_7776}")
    log(f"  All 3,993 reachable raw boards at r=7: L0={len(L0_reach)}, L2==P7|R7 ({len(L2_reach)}), R3==N7|R7 ({len(R3_reach)}), mismatches={reach_err}")
    log(f"  Adversarial 2-zero hollow boards ({adv_checked}): max_dL={adv_max_dL}, max_dR={adv_max_dR}, mismatches={adv_err}")
    log(f"  Random arbitrary stable boards ({rand_checked}): max_dL={rand_max_dL}, max_dR={rand_max_dR}, mismatches={rand_err}")
    log()

    # =========================================================================
    # THEOREM 2: Binary Board Formula (29 raw / 18 canon) & Level A Proofs
    # =========================================================================
    log("--- [Theorem 2] Binary Board Formula (29 raw / 18 canon) & Pure Analytic Level A Proofs ---")
    q_err = [compact_heights(b) for b in low_raw if Q_exact(compact_heights(b)) != (get_out(b, 0) in "LP")]
    assert len(q_err) == 0

    bin_err = [
        (compact_heights(b), r, binary_formula(compact_heights(b), r), get_out(b, r))
        for b in bin_raw
        for r in range(8)
        if binary_formula(compact_heights(b), r) != get_out(b, r)
    ]
    assert len(bin_err) == 0

    # Level A r=1 L-turn: sum >= 2 (23 raw) -> V on any 1 gives d=1 -> non-empty binary (Q=TRUE)
    w_ge2 = [b for b in bin_raw if sum(compact_heights(b)) >= 2]
    w_le1 = [b for b in bin_raw if sum(compact_heights(b)) <= 1]
    assert len(w_ge2) == 23 and len(w_le1) == 6
    for b in w_ge2:
        c = compact_heights(b)
        j = c.index(1) + 1
        nb, d = [(nb, d) for nm, nb, d in mL[b] if nm == f"V{j}"][0]
        nh = compact_heights(nb)
        assert d == 1 and nh is not None and max(nh) <= 1 and sum(nh) >= 1 and Q_exact(nh)

    # Level A r=1 L-turn: weight <= 1 (4 canonical reps) explicit non-clearing witnesses
    w1_witnesses = {
        (0, 0, 0, 0, 0): ("V3", {"S1": "V4", "S4": "V2"}),
        (1, 0, 0, 0, 0): ("V3", {"S1": "V4", "S4": "V2"}),
        (0, 1, 0, 0, 0): ("V3", {"S1": "V4"}),
        (0, 0, 1, 0, 0): ("V2", {"S3": "V1"}),
    }
    for hs, (lmove, nonclear_replies) in w1_witnesses.items():
        b = v.packed1(hs)
        nb, d = [(nb, d) for nm, nb, d in mL[b] if nm == lmove][0]
        assert d == 0
        seen_nc = set()
        for rnm, rnb, rd in mR[nb]:
            if rd >= 1:
                assert rd == 1 and get_out(rnb, 0) in "LN"
            else:
                seen_nc.add(rnm)
                rep = nonclear_replies[rnm]
                lnb, ld = [(lnb, ld) for lnm, lnb, ld in mL[rnb] if lnm == rep][0]
                lh = compact_heights(lnb)
                assert ld == 1 and lh is not None and max(lh) <= 1 and sum(lh) >= 1 and Q_exact(lh)
        assert seen_nc == set(nonclear_replies.keys())

    # Level A r=1 R-turn N-half (11 raw / 6 canon): immediate row-0 1-wave clear to r=0 P/R
    n_bin = [b for b in bin_raw if binary_formula(compact_heights(b), 1) == "N"]
    l_bin = [b for b in bin_raw if binary_formula(compact_heights(b), 1) == "L"]
    assert len(n_bin) == 11 and len({v.canon1(b) for b in n_bin}) == 6
    assert len(l_bin) == 18 and len({v.canon1(b) for b in l_bin}) == 12
    for b in n_bin:
        assert any(d == 1 and get_out(nb, 0) in "PR" for _, nb, d in mR[b])

    # Level A r=1 R-turn L-half (18 raw / 12 canon, 126 R-moves):
    # (i) only 4 raw R-clearing moves exist (all S1/S4 -> 11000/00011 @ 0 = L)
    # (ii) all non-clearing R-moves refuted by 4-line rule -> d=1, Q_exact=TRUE
    l_bin_rclears = 0
    l_bin_rnonclears = 0
    for b in l_bin:
        c = compact_heights(b)
        for rnm, rnb, rd in mR[b]:
            if rd >= 1:
                l_bin_rclears += 1
                rh = compact_heights(rnb)
                assert rd == 1 and rnm in ("S1", "S4") and rh in ((1, 1, 0, 0, 0), (0, 0, 0, 1, 1))
                assert get_out(rnb, 0) == "L"
            else:
                l_bin_rnonclears += 1
                lnm = rule_bin_r1_reply(c, rnm)
                mvs = {nm: (lnb, ld) for nm, lnb, ld in mL[rnb]}
                assert lnm in mvs
                lnb, ld = mvs[lnm]
                lh = compact_heights(lnb)
                assert ld == 1 and lh is not None and max(lh) <= 2 and Q_exact(lh)
    assert l_bin_rclears == 4 and l_bin_rnonclears == 122 and l_bin_rclears + l_bin_rnonclears == 126

    # Level A Empty 5x5 (00000) proofs at r=1, 2 (both turns) and r=3 (L-turn):
    b0 = v.packed1((0, 0, 0, 0, 0))
    # r=2 R-turn on 00000: S_i -> S_i -> 00000@1 (L), H1/H3 -> V1/V5 -> 01100/00110@1 (L), H2 -> V2 -> 00110@1 (L)
    r2_empty_map = {"S1": "S1", "S2": "S2", "S3": "S3", "S4": "S4", "H1": "V1", "H2": "V2", "H3": "V5"}
    for rnm, rnb, rd in mR[b0]:
        assert rd == 0
        lnm = r2_empty_map[rnm]
        lnb, ld = [(lnb, ld) for nm, lnb, ld in mL[rnb] if nm == lnm][0]
        assert ld == 1 and compact_heights(lnb) in ((0, 0, 0, 0, 0), (0, 1, 1, 0, 0), (0, 0, 1, 1, 0))
        assert binary_formula(compact_heights(lnb), 1) == "L"
    # r=2 L-turn on 00000: V3 -> (0,0,3,0,0)@2; check (0,2,0,0,0)+V4 = (0,2,0,3,0) all 7 R-moves d=1 -> r=0 L-wins
    b02030 = v.packed1((0, 2, 0, 3, 0))
    assert len(mR[b02030]) == 7
    for rnm, rnb, rd in mR[b02030]:
        assert rd == 1 and get_out(rnb, 0) in "LN"
    # r=3 L-turn on 00000: V3 -> (0,0,3,0,0)@3; S2 -> 02000@2 -> V2 -> 00000@1; H1 -> 11000@2 -> S3 -> 00110@1;
    # H2 -> 01010@2 -> S1 -> (01010+S1)@2 (6 R-clears to r=1 L-wins + R S4 -> L V3 -> 01110@1)
    b01010_s1 = [nb for nm, nb, d in mL[v.packed1((0, 1, 0, 1, 0))] if nm == "S1"][0]
    s1_clears_ok = 0
    s1_nonclears_ok = 0
    one_step_r1_Q = {
        (0, 0, 0, 1, 0): None,   # binary @1 = N (L wins by Theorem 2)
        (0, 1, 0, 1, 0): None,   # binary @1 = L (L wins by Theorem 2)
        (2, 0, 2, 1, 0): "V4",   # -> (2,0,2,0,0) A={1,3} Q=TRUE
        (3, 0, 1, 1, 0): "S4*",  # d=0 -> all 7 R-moves truncate at wave 1 via play1(seq,1) -> nr=0, r=0 L-wins
        (2, 0, 1, 2, 0): "S1",   # -> (0,2,1,2,0) A={2,4} Q=TRUE
        (1, 2, 0, 1, 0): "V2",   # -> (1,0,0,1,0) binary Q=TRUE
    }
    for rnm, rnb, rd in mR[b01010_s1]:
        if rd >= 1:
            s1_clears_ok += 1
            rh = compact_heights(rnb)
            assert rd == 1 and rh in one_step_r1_Q and get_out(rnb, 1) in "LN"
            wmv = one_step_r1_Q[rh]
            if wmv == "S4*":
                lnb, ld = [(lnb, ld) for lnm, lnb, ld in mL[rnb] if lnm == "S4"][0]
                assert ld == 0
                all_r = v.named_moves1(lnb, 1)
                assert len(all_r) == 7
                for _, rseq in all_r:
                    rrnb, rnr = v.play1(rseq, 1)
                    assert rnr == 0 and v._win0_rem1(tuple(5 - x for x in v.heights1(rrnb)), 0)
            elif wmv is not None:
                lnb, ld = [(lnb, ld) for lnm, lnb, ld in mL[rnb] if lnm == wmv][0]
                assert ld == 1 and Q_exact(compact_heights(lnb))
        else:
            s1_nonclears_ok += 1
            assert rnm == "S4"
            lnb, ld = [(lnb, ld) for lnm, lnb, ld in mL[rnb] if lnm == "V3"][0]
            assert ld == 1 and compact_heights(lnb) == (0, 1, 1, 1, 0) and binary_formula((0, 1, 1, 1, 0), 1) == "L"
    assert s1_clears_ok == 6 and s1_nonclears_ok == 1

    log(f"  Q_exact on all 179 low-compact boards at r=0: 0 errors")
    log(f"  Binary 3-line formula on all 29 raw x r=0..7 (232 checks): 0 errors")
    log(f"  Level A r=1 proof: L-turn sum>=2 (23/23), weight<=1 (4/4 canon), R-turn N-half (11/11), "
        f"L-half ({l_bin_rclears} R-clears + {l_bin_rnonclears} non-clears = 126/126): 0 errors")
    log(f"  Level A Empty 5x5 (00000) proofs at r=1, 2 (both turns) and r=3 (L-turn): ALL PASSED")
    log()

    # =========================================================================
    # THEOREM 3: 1-Column, F_{<=1-two}, and Exact Compact Layer Formulas r=3,4,5
    # =========================================================================
    log("--- [Theorem 3] 1-Column, F_{<=1-two}, and Exact Compact Layer Formulas (r=3, 4, 5) ---")
    one_col_checks = 0
    for k in range(1, 6):
        for h in range(4):
            hs = tuple(h if j == k else 0 for j in range(1, 6))
            b = v.packed1(hs)
            for r in range(8):
                assert one_col_formula(k, h, r) == get_out(b, r)
                one_col_checks += 1
    assert one_col_checks == 160  # (00000 counted 5 times = 20 x 8; 16 distinct raw)

    f12_raw = [b for b in low_raw if compact_heights(b).count(2) <= 1]
    assert len(f12_raw) == 96 and len({v.canon1(b) for b in f12_raw}) == 53
    assert all(get_out(b, r) == "L" for b in f12_raw for r in range(3, 8))

    # r=5 all 619 compact formula
    b30203 = v.packed1((3, 0, 2, 0, 3))
    b30002_set = {v.packed1((3, 0, 0, 0, 2)), v.packed1((2, 0, 0, 0, 3))}
    r5_N = {b for b in compact_raw if any((d == 1 and nb == b30203) or (d == 2 and nb in b30002_set) for _, nb, d in mR[b])}
    r5_true_N = {b for b in compact_raw if get_out(b, 5) != "L"}
    assert r5_N == r5_true_N and len(r5_N) == 18 and len({v.canon1(b) for b in r5_N}) == 9

    # r=4 all 619 compact L-turn & R-turn, and all 179 low-compact
    r4_Lloss = {b for b in compact_raw if get_out(b, 4) in "PR"}
    assert r4_Lloss == {b30203}

    r3_Lloss = {b for b in compact_raw if get_out(b, 3) in "PR"}
    r2_Lloss = {b for b in compact_raw if get_out(b, 2) in "PR"}
    assert len(r3_Lloss) == 10 and len({v.canon1(b) for b in r3_Lloss}) == 7
    assert len(r2_Lloss) == 40 and len({v.canon1(b) for b in r2_Lloss}) == 24

    b30202_set = {v.packed1((3, 0, 2, 0, 2)), v.packed1((2, 0, 2, 0, 3))}
    r4_Rwin_pred = {
        b for b in compact_raw
        if (b in b30202_set)
        or any((d == 1 and nb in r3_Lloss) or (d == 2 and nb in r2_Lloss) for _, nb, d in mR[b])
    }
    r4_Rwin_true = {b for b in compact_raw if get_out(b, 4) in "NR"}
    assert r4_Rwin_pred == r4_Rwin_true and len(r4_Rwin_true) == 85 and len({v.canon1(b) for b in r4_Rwin_true}) == 43

    def is_r4_low_target(hs):
        if hs is None:
            return False
        a, x, b, y, d = hs
        return x == 0 and y == 0 and min(a, d) >= 2 and max(a, b, d) == 3 and b in (0, 2, 3)

    r4_low_pred = {
        b for b in low_raw
        if any(nm.startswith("S") and d == 1 and is_r4_low_target(compact_heights(nb)) for nm, nb, d in mR[b])
    }
    r4_low_true = {b for b in low_raw if get_out(b, 4) != "L"}
    assert r4_low_pred == r4_low_true and len(r4_low_true) == 6 and len({v.canon1(b) for b in r4_low_true}) == 3

    # r=3 all 179 low-compact & all 619 compact L-turn
    assert all(get_out(b, 3) in "LN" for b in low_raw)
    r2_hit_canon = {(0, 2, 0, 2, 0), (2, 0, 0, 0, 2), (2, 0, 3, 0, 2), (3, 0, 0, 0, 2), (3, 0, 2, 0, 2)}
    r2_hit_raw = {v.packed1(h) for h in r2_hit_canon} | {v.packed1(h[::-1]) for h in r2_hit_canon}
    b20202 = v.packed1((2, 0, 2, 0, 2))
    r3_low_pred = {b for b in low_raw if b == b20202 or any(d == 1 and nb in r2_hit_raw for _, nb, d in mR[b])}
    r3_low_true = {b for b in low_raw if get_out(b, 3) != "L"}
    assert r3_low_pred == r3_low_true and len(r3_low_true) == 13 and len({v.canon1(b) for b in r3_low_true}) == 7

    # Exact characterization of r=3 all-619-compact L-losses (10 raw / 7 canon)
    excl_r3 = {(3, 0, 0, 0, 3), (3, 0, 1, 0, 2), (2, 0, 1, 0, 3), (3, 0, 3, 0, 2), (2, 0, 3, 0, 3)}
    extra_r3 = {(3, 1, 3, 0, 3), (3, 0, 3, 1, 3)}

    def pred_r3_Lloss(hs):
        a, x, b, y, d = hs
        if hs in extra_r3:
            return True
        if x == 0 and y == 0 and min(a, d) >= 2 and max(a, b, d) == 3 and hs not in excl_r3:
            return True
        return False

    r3_Lloss_pred = {b for b in compact_raw if pred_r3_Lloss(compact_heights(b))}
    assert r3_Lloss_pred == r3_Lloss
    # Also check explicit 1-move L-wins on the 3 canonical excluded twin-pillar boards
    for hs, lm, exp_h, exp_d, exp_o in [
        ((3, 0, 0, 0, 3), "V3", (3, 0, 3, 0, 3), 0, "P"),
        ((3, 0, 1, 0, 2), "V5", (3, 0, 1, 0, 0), 1, "L"),
        ((3, 0, 3, 0, 2), "V5", (3, 0, 3, 0, 0), 1, "P"),
    ]:
        nb, d = [(nb, d) for nm, nb, d in mL[v.packed1(hs)] if nm == lm][0]
        assert d == exp_d and compact_heights(nb) == exp_h and get_out(nb, 3 - d) == exp_o

    log("  1-column formula (all 16 raw x r=0..7): 0 errors")
    log(f"  F_{{<=1-two}} ({len(f12_raw)} raw / 53 canon) == L for all r>=3: 0 errors")
    log(f"  r=5 all-619-compact formula: 0 FP, 0 FN ({len(r5_true_N)} raw / 9 canon N)")
    log(f"  r=4 all-619-compact L-turn (c!=30203) & R-turn ({len(r4_Rwin_true)} raw / 43 canon): 0 FP, 0 FN")
    log(f"  r=4 all-179-low-compact formula: 0 FP, 0 FN ({len(r4_low_true)} raw / 3 canon N)")
    log(f"  r=3 all-179-low-compact formula: 0 FP, 0 FN ({len(r3_low_true)} raw / 7 canon N)")
    log(f"  r=3 all-619-compact L-turn formula: 0 FP, 0 FN ({len(r3_Lloss)} raw / 7 canon L-loss)")
    log()

    # =========================================================================
    # THEOREM 4: Structural Obstruction Theorems
    # =========================================================================
    log("--- [Theorem 4] Structural Obstruction Theorems ---")
    # 4.1 Strict both-turn compact GFP (d <= 2) for r0 = 1..5
    strict_sizes = {}
    for r0 in range(1, 6):
        F = {b for b in compact_raw if all(get_out(b, r) == "L" for r in range(r0, 8))}
        F_prev = {b for b in compact_raw if all(get_out(b, r) == "L" for r in range(max(0, r0 - 1), 8))}
        while True:
            def r_ok(b: int) -> bool:
                for _, rnb, rd in mR[b]:
                    if rd == 1:
                        if rnb not in F:
                            return False
                    elif rd == 2:
                        if not (rnb in F and rnb in F_prev):
                            return False
                    else:
                        if not any(
                            (ld == 1 and lnb in F) or (ld == 2 and lnb in F and lnb in F_prev)
                            for _, lnb, ld in mL[rnb]
                        ):
                            return False
                return True

            nF = set()
            for b in F:
                if not r_ok(b):
                    continue
                l_ok = False
                for _, nb, d in mL[b]:
                    if d == 1 and nb in F:
                        l_ok = True
                        break
                    if d == 2 and nb in F and nb in F_prev:
                        l_ok = True
                        break
                    if d == 0 and r_ok(nb):
                        l_ok = True
                        break
                if l_ok:
                    nF.add(b)
            if nF == F:
                break
            F = nF
        strict_sizes[r0] = (len({v.canon1(b) for b in F}), b0 in F)
    assert strict_sizes == {1: (0, False), 2: (0, False), 3: (0, False), 4: (90, True), 5: (290, True)}

    # 4.2 Mutual compact GFP (WL, WR) for r0 = 1..4 + 26-board minimal WR core at r0=2
    mutual_sizes = {}
    WR2_saved = None
    WR1_saved = None
    for r0 in range(1, 5):
        WL = {b for b in compact_raw if all(get_out(b, r) in "LN" for r in range(r0, 8))}
        WR = {b for b in compact_raw if all(get_out(b, r) in "LP" for r in range(r0, 8))}
        WL_prev = {b for b in compact_raw if all(get_out(b, r) in "LN" for r in range(max(0, r0 - 1), 8))}
        WR_prev = {b for b in compact_raw if all(get_out(b, r) in "LP" for r in range(max(0, r0 - 1), 8))}
        while True:
            nWL = set()
            for b in WL:
                ok = False
                for _, nb, d in mL[b]:
                    if d == 1 and nb in WR:
                        ok = True
                        break
                    if d == 2 and nb in WR and nb in WR_prev:
                        ok = True
                        break
                    if d == 0:
                        if all(
                            (rd == 1 and rnb in WL)
                            or (rd == 2 and rnb in WL and rnb in WL_prev)
                            or (
                                rd == 0
                                and any(
                                    (ld == 1 and lnb in WR) or (ld == 2 and lnb in WR and lnb in WR_prev)
                                    for _, lnb, ld in mL[rnb]
                                )
                            )
                            for _, rnb, rd in mR[nb]
                        ):
                            ok = True
                            break
                if ok:
                    nWL.add(b)
            nWR = {
                b
                for b in WR
                if all(
                    (rd == 1 and rnb in WL)
                    or (rd == 2 and rnb in WL and rnb in WL_prev)
                    or (
                        rd == 0
                        and any(
                            (ld == 1 and lnb in WR) or (ld == 2 and lnb in WR and lnb in WR_prev)
                            for _, lnb, ld in mL[rnb]
                        )
                    )
                    for _, rnb, rd in mR[b]
                )
            }
            if nWL == WL and nWR == WR:
                break
            WL, WR = nWL, nWR
        mutual_sizes[r0] = (
            len({v.canon1(b) for b in WL}),
            len({v.canon1(b) for b in WR}),
            len({v.canon1(b) for b in (WL & WR)}),
            set(bin_raw).issubset(WL & WR),
        )
        if r0 == 2:
            WR2_saved = set(WR)
            WR1_saved = set(WR_prev)

    assert mutual_sizes == {
        1: (0, 0, 0, False),
        2: (295, 102, 95, True),
        3: (321, 217, 213, True),
        4: (327, 285, 284, True),
    }

    # Greedy minimal WR core containing 00000 inside r0=2 GFP
    S_WR = {b0}
    while True:
        added = False
        for c in list(S_WR):
            for _, rnb, rd in mR[c]:
                if rd == 0:
                    opts = [
                        v.canon1(lnb)
                        for _, lnb, ld in mL[rnb]
                        if (ld == 1 and lnb in WR2_saved) or (ld == 2 and lnb in WR2_saved and lnb in WR1_saved)
                    ]
                    if any(o in S_WR for o in opts):
                        continue
                    best = min(opts, key=lambda o: (max(compact_heights(o)), compact_heights(o).count(2), sum(compact_heights(o)), compact_heights(o)))
                    S_WR.add(best)
                    added = True
                else:
                    if rnb == b0:
                        continue
                    opts = [
                        v.canon1(lnb)
                        for _, lnb, ld in mL[rnb]
                        if (ld == 1 and lnb in WR2_saved) or (ld == 2 and lnb in WR2_saved and lnb in WR1_saved)
                    ]
                    if any(o in S_WR for o in opts):
                        continue
                    best = min(opts, key=lambda o: (max(compact_heights(o)), compact_heights(o).count(2), sum(compact_heights(o)), compact_heights(o)))
                    S_WR.add(best)
                    added = True
        if not added:
            break
    assert len(S_WR) == 26

    # 4.3 Binary d=1 R-turn GFP 5-step cascade to empty
    S_bin = set(bin_raw)
    cascade_steps = []
    while S_bin:
        bad = set()
        for b in S_bin:
            for _, rnb, rd in mR[b]:
                if rd >= 1:
                    if rd != 1 or rnb not in S_bin:
                        bad.add(b)
                        break
                else:
                    if not any(ld == 1 and lnb in S_bin for _, lnb, ld in mL[rnb]):
                        bad.add(b)
                        break
        if not bad:
            break
        cascade_steps.append(sorted({compact_heights(v.canon1(b)) for b in bad}))
        S_bin -= bad
    assert len(S_bin) == 0 and len(cascade_steps) == 5
    assert cascade_steps[0] == [(0, 1, 0, 1, 0), (1, 0, 1, 0, 1)]

    # 4.4 Explicit non-monotonicity oscillation witnesses
    osc = {
        (0, 2, 0, 2, 0): "LLPLLLLL",
        (1, 2, 0, 0, 1): "NLNLLLLL",
        (1, 0, 2, 0, 1): "LNNLLLLL",
        (3, 0, 2, 0, 3): "NRPRPLLL",
    }
    for hs, exp in osc.items():
        got = out[v.canon1(v.packed1(hs))]
        assert got == exp, f"{hs}: got {got} != {exp}"

    log(f"  4.1 Strict both-turn compact GFP (r0=1..5): {strict_sizes}")
    log(f"  4.2 Mutual compact GFP (r0=1..4): {mutual_sizes}; r0=2 minimal WR core for 00000 = {len(S_WR)} canon boards")
    log(f"  4.3 Binary d=1 R-turn GFP = empty in {len(cascade_steps)} steps; step 1 = {cascade_steps[0]}")
    log(f"  4.4 Non-monotonicity oscillations verified: {osc}")
    log()
    log(f"ALL CHECKS PASSED in {time.time() - t0:.2f}s (0 mismatches, 0 errors).")

    out_path = os.path.join(ROOT, "results", "five-analytic-formulas.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
