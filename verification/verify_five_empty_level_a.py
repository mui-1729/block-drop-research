#!/usr/bin/env python3
r"""Independent verification for proofs/shared-clear-five-empty-level-a.md:
  - Theorem 1 (Pure Analytic Level A):
      * Lemma 1.1 (2-Wave Clear Mass <= 6 Lemma) over all 619 compact raw boards
        (484 2-wave R-clears, 394 2-wave L-clears -> 0 ever hit (3,0,2,0,3)).
      * Lemma 1.2 (Refined Theorem A r=5 N-Avoidance Lemma) across all 5 cases
        (H(m=0) <= 5, H(m=1) <= 7, S(m=1) <= 7, H(m=2) strictly low-compact max<=2,
         S(m=0) mass<=8 with multiset {0,0,2,3,3} avoiding (3,2,0,0,3)/(3,0,0,2,3)),
        tightening pure-analytic compact induction from r >= 7 down to r >= 6!
  - Theorem 2 (Self-Contained 9-Board Z_2^2-Cube Proof of Empty 5x5 for ALL r >= 1):
      * Completely self-contained verification using ONLY exact rules (named_moves1, play1),
        exact r=0 (_win0_rem1 / Q_exact), and Level A Theorem 2 (B1@1 4-line rule).
        ZERO external r=1..3 strategy tables and ZERO minimax table dependency for validity!
      * High-budget core CORE9 (9 canonical low-compact boards: 5 binary + Z_2^2 even cube
        {(a,2,0,b,0) : a,b in {0,2}}) for all r >= 4 (all d=2 targets in {00000,01000,22000}).
      * Layer r=3 (same 9 boards of CORE9, 3 single-forced-move d=0 subbranches).
      * Layer r=2 (9 boards: CORE9\{02000} U {11101}, 4 single-forced-move d=0 subbranches).
      * Layer r=1 (Level A B1@1 + 6 tiny non-binary boards: 2 L-turn + 4 R-turn -> r=0).
      * Universal L-turn opening on 00000: S1 -> (2,2,0,0,0) for all r >= 2 (and V3 at r=1).

Run with: python -B verification/verify_five_empty_level_a.py
"""

from __future__ import annotations

import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "verification"))
import verify_five_all_boards_winning as v  # noqa: E402
from verify_five_analytic_formulas import (  # noqa: E402
    Q_exact,
    binary_formula,
    compact_heights,
)


def canon_hs(hs: tuple[int, ...]) -> tuple[int, ...]:
    rev = hs[::-1]
    return hs if hs <= rev else rev


def win0_L(b: int) -> bool:
    """True iff Left wins on L-turn at r=0 from board b (pure analytic q)."""
    return v._win0_rem1(tuple(5 - x for x in v.heights1(b)), 0)


def win0_R(b: int) -> bool:
    """True iff Left wins on R-turn at r=0 from board b (pure analytic Q/q)."""
    return v._win0_rem1(tuple(5 - x for x in v.heights1(b)), 1)


def is_bin_Lwin_r1(hs) -> bool:
    """True iff hs is a stable binary board (all 29 raw win on L-turn at r=1, Level A Thm 2)."""
    return hs is not None and max(hs) <= 1


def is_bin_Rwin_r1(hs) -> bool:
    """True iff hs is in the 18-raw Level A r=1 L-half of B1 (Theorem 2)."""
    return hs is not None and max(hs) <= 1 and binary_formula(hs, 1) == "L"


def get_move_seq(b: int, turn: int, name: str):
    for nm, seq in v.named_moves1(b, turn):
        if nm == name:
            return seq
    raise AssertionError(f"Illegal move {name} on turn={turn}, sky={v.heights1(b)}")


# =============================================================================
# EXPLICIT 33-ROW SELF-CONTAINED STRATEGY FOR EMPTY 5x5 (ALL r >= 1)
#   9 rows at r >= 4 (CORE9)
#   9 rows at r = 3  (same CORE9)
#   9 rows at r = 2  (CORE9 \ {02000} U {11101})
#   6 rows at r = 1  (2 L-turn + 4 R-turn non-binary -> r = 0)
#   0 rows at r = 0  (Level A q / Q(y))
# =============================================================================

CORE9_ORDER = [
    (0, 0, 0, 0, 0),
    (0, 1, 0, 0, 0),
    (0, 1, 0, 1, 0),
    (0, 1, 1, 0, 0),
    (1, 1, 0, 1, 0),
    (0, 2, 0, 0, 0),
    (0, 2, 0, 2, 0),
    (2, 2, 0, 0, 0),
    (2, 2, 0, 2, 0),
]
CORE9_CANON = {canon_hs(h) for h in CORE9_ORDER}
CORE9_D2_ALLOWED = {canon_hs(h) for h in [(0, 0, 0, 0, 0), (0, 1, 0, 0, 0), (2, 2, 0, 0, 0)]}

# Each entry: board_hs -> {r_move: l_reply} (all 1-round total clears d in {1, 2} back to CORE9)
CORE9_RGE4: dict[tuple[int, ...], dict[str, str]] = {
    (0, 0, 0, 0, 0): {"S1": "S1", "S2": "S2", "S3": "S1", "S4": "S2", "H1": "V1", "H2": "V2", "H3": "V5"},
    (0, 1, 0, 0, 0): {"S1": "S1", "S2": "S2", "S3": "S3", "S4": "S4", "H1": "S4", "H2": "V2", "H3": "S1"},
    (0, 1, 0, 1, 0): {"S1": "S3", "S2": "S4", "S3": "S1", "S4": "S2", "H1": "V4", "H2": "V3", "H3": "V2"},
    (0, 1, 1, 0, 0): {"S1": "S3", "S2": "S4", "S3": "S1", "S4": "V5", "H1": "S4", "H2": "S2", "H3": "V3"},
    (1, 1, 0, 1, 0): {"S1": "S3", "S2": "S4", "S3": "S1", "S4": "S2", "H1": "S1", "H2": "V1", "H3": "V1"},
    (0, 2, 0, 0, 0): {"S1": "V1", "S2": "V3", "S3": "S2", "S4": "S4", "H1": "V4", "H2": "V1", "H3": "V2"},
    (0, 2, 0, 2, 0): {"S1": "S2", "S2": "S1", "S3": "S2", "S4": "S3", "H1": "V4", "H2": "V1", "H3": "V2"},
    (2, 2, 0, 0, 0): {"S1": "S1", "S2": "S2", "S3": "S1", "S4": "S1", "H1": "V4", "H2": "V1", "H3": "V1"},
    (2, 2, 0, 2, 0): {"S1": "S1", "S2": "V2", "S3": "S4", "S4": "S3", "H1": "V4", "H2": "V1", "H3": "S1"},
}

# Layer r = 3 (same 9 boards of CORE9).
# Value is either:
#   - str: Left reply name (1-round clear into LAYER_R2 @ 2, B1@1, or R1_NONBIN_R @ 1)
#   - ("L00000", "S1"): R clears d=1 straight to 00000@2 (L-turn), Left plays S1 -> 22000@2 in LAYER_R2
#   - ("D0", l_move, {forced_r_move: l_reply_2}): single-forced-move d=0 branch -> B1@1!
LAYER_R3: dict[tuple[int, ...], dict[str, object]] = {
    (0, 0, 0, 0, 0): {"S1": "S1", "S2": "S2", "S3": "S1", "S4": "S2", "H1": "V1", "H2": "V2", "H3": "V5"},
    (0, 1, 0, 0, 0): {"S1": "S1", "S2": "S2", "S3": "S3", "S4": "V2", "H1": "S4", "H2": "V2", "H3": ("L00000", "S1")},
    (0, 1, 0, 1, 0): {"S1": "S1", "S2": "S2", "S3": "S1", "S4": "S2", "H1": "V4", "H2": "V3", "H3": "V2"},
    (0, 1, 1, 0, 0): {"S1": "S3", "S2": "S2", "S3": "S1", "S4": "S2", "H1": "S4", "H2": "S2", "H3": "V3"},
    (1, 1, 0, 1, 0): {"S1": "S1", "S2": "S4", "S3": "S1", "S4": "S2", "H1": "S1", "H2": "V1", "H3": "V4"},
    (0, 2, 0, 0, 0): {"S1": "V1", "S2": "V3", "S3": "V3", "S4": "V2", "H1": "V4", "H2": "V1", "H3": "V2"},
    (0, 2, 0, 2, 0): {
        "S1": "S2", "S2": "S1", "S3": "S2", "S4": "S3",
        "H1": ("D0", "S3", {"S1": "V4"}),
        "H2": "V1",
        "H3": ("D0", "S2", {"S4": "V2"}),
    },
    (2, 2, 0, 0, 0): {
        "S1": ("L00000", "S1"), "S2": "V1", "S3": ("L00000", "S1"),
        "S4": "V1", "H1": "V4", "H2": "S1", "H3": "S3",
    },
    (2, 2, 0, 2, 0): {
        "S1": "V4", "S2": "S2", "S3": "S4", "S4": "S3",
        "H1": "V4", "H2": "V1",
        "H3": ("D0", "S2", {"S4": "S1"}),
    },
}

# Layer r = 2 (9 canonical boards: CORE9 \ {02000} U {11101}).
# Value is either:
#   - None: R itself clears (d=1) directly into B1@1 (L-turn) or R1_NONBIN_L @ 1!
#   - str: Left reply name -> directly into r=0 (Q/q), B1@1 (R-turn), or R1_NONBIN_R @ 1!
#   - ("D0", l_move, {forced_r_move: l_reply_2}): single-forced-move d=0 branch -> r=0 (Q/q)!
LAYER_R2_ORDER = [h for h in CORE9_ORDER if h != (0, 2, 0, 0, 0)] + [(1, 1, 1, 0, 1)]
LAYER_R2_CANON = {canon_hs(h) for h in LAYER_R2_ORDER}

LAYER_R2: dict[tuple[int, ...], dict[str, object]] = {
    (0, 0, 0, 0, 0): {"S1": "S1", "S2": "S2", "S3": "S1", "S4": "S2", "H1": "V1", "H2": "V2", "H3": "V5"},
    (0, 1, 0, 0, 0): {"S1": "S1", "S2": "S2", "S3": "S1", "S4": "S2", "H1": "V2", "H2": "V2", "H3": None},
    (0, 1, 0, 1, 0): {"S1": "S3", "S2": "S4", "S3": "S1", "S4": "S2", "H1": "V2", "H2": "V3", "H3": "V4"},
    (0, 1, 1, 0, 0): {"S1": "S1", "S2": "S2", "S3": "S1", "S4": None, "H1": "S4", "H2": "V5", "H3": "V2"},
    (1, 1, 0, 1, 0): {"S1": "S3", "S2": "S4", "S3": "S1", "S4": "S2", "H1": "S1", "H2": "V1", "H3": "V4"},
    (0, 2, 0, 2, 0): {
        "S1": "S1", "S2": "S2", "S3": "S1", "S4": "S2",
        "H1": ("D0", "S3", {"S1": "V4"}),
        "H2": "V1",
        "H3": ("D0", "S2", {"S4": "V2"}),
    },
    (2, 2, 0, 0, 0): {"S1": None, "S2": None, "S3": None, "S4": "V3", "H1": "S1", "H2": "S1", "H3": None},
    (2, 2, 0, 2, 0): {
        "S1": None, "S2": "V2", "S3": "V2", "S4": "S4",
        "H1": ("D0", "S3", {"S1": "V4"}),
        "H2": "V1",
        "H3": ("D0", "S2", {"S4": "S1"}),
    },
    (1, 1, 1, 0, 1): {"S1": "S1", "S2": "S4", "S3": "S1", "S4": "S2", "H1": "S4", "H2": "V1", "H3": "V2"},
}

# Layer r = 1 non-binary boards (ONLY 6 boards total: 2 L-turn + 4 R-turn -> directly to r=0!)
R1_NONBIN_L: dict[tuple[int, ...], str] = {
    (0, 2, 0, 0, 0): "V4",  # -> (0,2,0,3,0), all 7 R-moves clear via play1(1) -> r=0 L-wins
    (2, 0, 2, 0, 0): "V4",  # -> (2,0,2,3,0), all 7 R-moves clear via play1(1) -> r=0 L-wins
}
R1_NONBIN_L_CANON = {canon_hs(h) for h in R1_NONBIN_L}

# R-turn r=1 non-binary:
#   None -> R clears via play1(1) straight to r=0 L-win
#   str  -> L replies via play1(1) straight to r=0 R-win (Q/q)
#   ("D0", l_move, {r_move: None_if_R_clears_to_r0_Lwin_else_l_reply_to_r0_Rwin})
R1_NONBIN_R: dict[tuple[int, ...], dict[str, object]] = {
    (0, 0, 2, 0, 0): {
        "S1": "V4", "S2": None, "S3": None, "S4": "V2",
        "H1": ("D0", "S1", {"S3": None, "S4": "S4", "H3": None}),
        "H2": "V1",
        "H3": ("D0", "S4", {"S1": "S1", "S2": None, "H1": None}),
    },
    (0, 2, 0, 2, 0): {
        "S1": None, "S2": None, "S3": None, "S4": None,
        "H1": ("D0", "S3", {"S1": None}),
        "H2": "V1",
        "H3": ("D0", "S2", {"S4": None}),
    },
    (2, 2, 0, 2, 0): {
        "S1": None, "S2": None, "S3": None, "S4": None,
        "H1": ("D0", "S3", {"S1": None}),
        "H2": "V1",
        "H3": ("D0", "S2", {"S4": None}),
    },
    (0, 1, 1, 0, 2): {
        "S1": "S3", "S2": "V4", "S3": "S1", "S4": None,
        "H1": "V4", "H2": None,
        "H3": ("D0", "S2", {"S4": None}),
    },
}
R1_NONBIN_R_CANON = {canon_hs(h) for h in R1_NONBIN_R}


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

    all_raw = set()
    for cb in data["boards"]:
        all_raw.add(cb)
        all_raw.add(v.mirror1(cb))
    compact_raw = [b for b in all_raw if compact_heights(b) is not None]
    assert len(compact_raw) == 619

    log("=== Non-Impartial 5x5 Pure Analytic r>=6 Tightening & Self-Contained 9-Board Empty 5x5 Proof ===")
    log()

    # =========================================================================
    # THEOREM 1: Pure Analytic Level A (2-Wave Mass <= 6 & Refined Thm A r=5 N-Avoidance)
    # =========================================================================
    log("--- [Theorem 1] Pure Analytic Level A: 2-Wave Mass <= 6 & Refined Thm A r=5 N-Avoidance ---")
    b30203 = v.packed1((3, 0, 2, 0, 3))
    for turn_name, turn in [("R", 1), ("L", 0)]:
        v2_cnt = h2_cnt = both_cnt = 0
        v2_max_mass = h2_max_mass = 0
        for b in compact_raw:
            for _, seq in v.named_moves1(b, turn):
                if len(seq) == 3:
                    h1 = compact_heights(seq[1])
                    h2 = compact_heights(seq[2])
                    assert h1 is not None and h2 is not None
                    has_v2 = any(x >= 4 for x in h1)
                    has_h2 = (min(h1[:4]) > 0) or (min(h1[1:]) > 0)
                    if has_v2 and has_h2:
                        both_cnt += 1
                    elif has_v2:
                        v2_cnt += 1
                        assert h2.count(0) >= 3 and sum(h2) <= 6
                        v2_max_mass = max(v2_max_mass, sum(h2))
                    else:
                        assert has_h2
                        h2_cnt += 1
                        assert max(h2) <= 2 and h2.count(0) >= 2 and sum(h2) <= 6
                        h2_max_mass = max(h2_max_mass, sum(h2))
                    assert seq[2] != b30203
        assert both_cnt == 0
        if turn == 1:
            assert v2_cnt == 188 and h2_cnt == 296 and v2_max_mass == 6 and h2_max_mass == 6
        else:
            assert v2_cnt == 188 and h2_cnt == 206 and v2_max_mass == 6 and h2_max_mass == 5
        log(f"  Lemma 1.1 ({turn_name} 2-wave clears: {v2_cnt + h2_cnt} raw): "
            f"wave2_V={v2_cnt} (zeros>=3, max_mass={v2_max_mass}), "
            f"wave2_H={h2_cnt} (max_h<=2, zeros>=2, max_mass={h2_max_mass}), both=0, hit_30203=0")

    # Lemma 1.2: Refined Theorem A 5 cases across all 1,065 raw non-clearing R-moves
    r5_N_raw = {b for b in compact_raw if out[v.canon1(b)][5] != "L"}
    assert len(r5_N_raw) == 18
    case_stats: dict[str, list[int]] = {}
    d2_landings = set()
    total_nc = 0
    for b in compact_raw:
        h = compact_heights(b)
        for rnm, rseq in v.named_moves1(b, 1):
            if len(rseq) > 1:
                continue
            total_nc += 1
            kind = rnm[0]
            c = int(rnm[1]) - 1
            m = max(h[c : c + (2 if kind == "S" else 3)])
            key = f"{kind}(m={m})"
            lmv = v.refined_thm_a(b, rnm)
            assert lmv is not None
            lseq = get_move_seq(rseq[0], 0, lmv)
            ld = len(lseq) - 1
            assert ld in (1, 2)
            lh = compact_heights(lseq[-1])
            assert lh is not None
            assert lseq[-1] not in r5_N_raw
            if ld == 2:
                d2_landings.add(canon_hs(lh))
            if key == "H(m=0)":
                assert sum(lh) <= 5
            elif key == "H(m=1)":
                assert sum(lh) <= 7
            elif key == "S(m=1)":
                assert sum(lh) <= 7
            elif key == "H(m=2)":
                assert max(lh) <= 2 and sum(lh) <= 8
            elif key == "S(m=0)":
                assert sum(lh) <= 8
                if sum(lh) == 8:
                    assert sorted(lh) == [0, 0, 2, 3, 3]
                    assert lh not in ((3, 2, 0, 0, 3), (3, 0, 0, 2, 3))
            case_stats.setdefault(key, []).append(sum(lh))
    assert total_nc == 1065
    assert d2_landings == {(0, 0, 0, 0, 0), (0, 0, 0, 0, 1), (0, 0, 0, 0, 2)}
    log(f"  Lemma 1.2 (Refined Thm A across all {total_nc} raw non-clearing R-moves): 0 hits on r=5 N-boards!")
    for key in sorted(case_stats):
        vals = case_stats[key]
        log(f"    {key}: count={len(vals)}, max_mass={max(vals)}")
    log(f"    d=2 landings (canon): {sorted(d2_landings)} (all single-col @ r=4 -> L)")
    log()

    # =========================================================================
    # THEOREM 2: Self-Contained 9-Board Z_2^2-Cube Proof of Empty 5x5 (ALL r >= 1)
    # =========================================================================
    log("--- [Theorem 2] Self-Contained 9-Board Z_2^2-Cube Proof of Empty 5x5 (ALL r >= 1) ---")

    # 2.1 Verify R1_NONBIN_L (2 boards -> all 7 R-moves clear via play1(1) to r=0 L-wins)
    for hs, lmv in R1_NONBIN_L.items():
        b = v.packed1(hs)
        lseq = get_move_seq(b, 0, lmv)
        nb, nr = v.play1(lseq, 1)
        assert nr == 1  # d = 0
        rmvs = v.named_moves1(nb, 1)
        assert len(rmvs) == 7
        for rnm, rseq in rmvs:
            rnb, rnr = v.play1(rseq, 1)
            assert rnr == 0 and win0_L(rnb), f"R1_NONBIN_L fail: {hs}+{lmv}+{rnm}"
    log(f"  [r=1 L-turn non-binary] {len(R1_NONBIN_L)}/2 boards verified (all 7 R-moves -> r=0 L-win, 0 errors)")

    # 2.2 Verify R1_NONBIN_R (4 boards -> directly to r=0 via play1(1))
    r1_r_branches = 0
    for hs, replies in R1_NONBIN_R.items():
        b = v.packed1(hs)
        rmvs = v.named_moves1(b, 1)
        assert {nm for nm, _ in rmvs} == set(replies.keys())
        for rnm, rseq in rmvs:
            r1_r_branches += 1
            rnb, rnr = v.play1(rseq, 1)
            spec = replies[rnm]
            if spec is None:
                assert rnr == 0 and win0_L(rnb), f"R1_NONBIN_R R-clear fail: {hs}+{rnm}"
            elif isinstance(spec, str):
                assert rnr == 1
                lseq = get_move_seq(rnb, 0, spec)
                lnb, lnr = v.play1(lseq, 1)
                assert lnr == 0 and win0_R(lnb), f"R1_NONBIN_R L-clear fail: {hs}+{rnm}+{spec}"
                lh = compact_heights(lnb)
                if lh is not None and max(lh) <= 2:
                    assert Q_exact(lh)
            else:
                tag, lmv, submap = spec
                assert tag == "D0" and rnr == 1
                lseq = get_move_seq(rnb, 0, lmv)
                lnb, lnr = v.play1(lseq, 1)
                assert lnr == 1
                rrmvs = v.named_moves1(lnb, 1)
                assert {nm for nm, _ in rrmvs} == set(submap.keys())
                for rrnm, rrseq in rrmvs:
                    rrnb, rrnr = v.play1(rrseq, 1)
                    sub_spec = submap[rrnm]
                    if sub_spec is None:
                        assert rrnr == 0 and win0_L(rrnb)
                    else:
                        assert rrnr == 1
                        llseq = get_move_seq(rrnb, 0, sub_spec)
                        llnb, llnr = v.play1(llseq, 1)
                        assert llnr == 0 and win0_R(llnb)
    log(f"  [r=1 R-turn non-binary] {len(R1_NONBIN_R)}/4 boards ({r1_r_branches} R-moves -> r=0, 0 errors)")

    # 2.3 Verify LAYER_R2 (9 boards -> strictly into r=0, B1@1, R1_NONBIN_L, R1_NONBIN_R)
    r2_moves = 0
    r2_d0_cnt = 0
    for hs in LAYER_R2_ORDER:
        b = v.packed1(hs)
        replies = LAYER_R2[hs]
        rmvs = v.named_moves1(b, 1)
        assert {nm for nm, _ in rmvs} == set(replies.keys())
        for rnm, rseq in rmvs:
            r2_moves += 1
            rnb, rnr = v.play1(rseq, 2)
            spec = replies[rnm]
            if spec is None:
                assert rnr == 1
                rh = compact_heights(rnb)
                assert is_bin_Lwin_r1(rh) or (rh is not None and canon_hs(rh) in R1_NONBIN_L_CANON)
            elif isinstance(spec, str):
                lseq = get_move_seq(rnb, 0, spec)
                lnb, lnr = v.play1(lseq, rnr)
                if lnr == 0:
                    assert win0_R(lnb)
                else:
                    assert lnr == 1
                    lh = compact_heights(lnb)
                    assert is_bin_Rwin_r1(lh) or (lh is not None and canon_hs(lh) in R1_NONBIN_R_CANON)
            else:
                tag, lmv, submap = spec
                assert tag == "D0" and rnr == 2
                r2_d0_cnt += 1
                lseq = get_move_seq(rnb, 0, lmv)
                lnb, lnr = v.play1(lseq, 2)
                assert lnr == 2
                rrmvs = v.named_moves1(lnb, 1)
                assert len(rrmvs) == 1 and {nm for nm, _ in rrmvs} == set(submap.keys())
                for rrnm, rrseq in rrmvs:
                    rrnb, rrnr = v.play1(rrseq, 2)
                    assert rrnr == 1
                    llseq = get_move_seq(rrnb, 0, submap[rrnm])
                    llnb, llnr = v.play1(llseq, 1)
                    assert llnr == 0 and win0_R(llnb)
    log(f"  [r=2 layer] {len(LAYER_R2_ORDER)}/9 boards ({r2_moves} R-moves, {r2_d0_cnt} 1-forced-move d=0 branches -> r=0/r=1, 0 errors)")

    # 2.4 Verify LAYER_R3 (same 9 boards of CORE9 -> strictly into LAYER_R2 @ 2, B1@1, R1_NONBIN_R @ 1)
    r3_moves = 0
    r3_d0_cnt = 0
    for hs in CORE9_ORDER:
        b = v.packed1(hs)
        replies = LAYER_R3[hs]
        rmvs = v.named_moves1(b, 1)
        assert {nm for nm, _ in rmvs} == set(replies.keys())
        for rnm, rseq in rmvs:
            r3_moves += 1
            rnb, rnr = v.play1(rseq, 3)
            spec = replies[rnm]
            if isinstance(spec, tuple) and spec[0] == "L00000":
                assert rnr == 2 and compact_heights(rnb) == (0, 0, 0, 0, 0)
                lseq = get_move_seq(rnb, 0, spec[1])
                lnb, lnr = v.play1(lseq, 2)
                assert lnr == 2 and canon_hs(compact_heights(lnb)) in LAYER_R2_CANON
            elif isinstance(spec, str):
                lseq = get_move_seq(rnb, 0, spec)
                lnb, lnr = v.play1(lseq, rnr)
                lh = compact_heights(lnb)
                if lnr == 2:
                    assert lh is not None and canon_hs(lh) in LAYER_R2_CANON, f"r=3 target not in LAYER_R2: {hs}+{rnm}+{spec}->{lh}"
                elif lnr == 1:
                    assert is_bin_Rwin_r1(lh) or (lh is not None and canon_hs(lh) in R1_NONBIN_R_CANON), f"r=3 target not in r=1: {hs}+{rnm}+{spec}->{lh}"
                else:
                    raise AssertionError(f"Unexpected lnr={lnr} for {hs}+{rnm}+{spec}")
            else:
                tag, lmv, submap = spec
                assert tag == "D0" and rnr == 3
                r3_d0_cnt += 1
                lseq = get_move_seq(rnb, 0, lmv)
                lnb, lnr = v.play1(lseq, 3)
                assert lnr == 3
                rrmvs = v.named_moves1(lnb, 1)
                assert len(rrmvs) == 1 and {nm for nm, _ in rrmvs} == set(submap.keys())
                for rrnm, rrseq in rrmvs:
                    rrnb, rrnr = v.play1(rrseq, 3)
                    assert rrnr == 2
                    llseq = get_move_seq(rrnb, 0, submap[rrnm])
                    llnb, llnr = v.play1(llseq, 2)
                    assert llnr == 1 and is_bin_Rwin_r1(compact_heights(llnb))
    log(f"  [r=3 layer] {len(CORE9_ORDER)}/9 boards ({r3_moves} R-moves, {r3_d0_cnt} 1-forced-move d=0 branches -> r=2/r=1, 0 errors)")

    # 2.5 Verify CORE9_RGE4 (all r >= 4) & Z_2^2 cube flip law & universal opening S1 -> 22000
    core_moves = 0
    d2_seen = set()
    for hs in CORE9_ORDER:
        b = v.packed1(hs)
        replies = CORE9_RGE4[hs]
        rmvs = v.named_moves1(b, 1)
        assert {nm for nm, _ in rmvs} == set(replies.keys())
        for rnm, rseq in rmvs:
            core_moves += 1
            lmv = replies[rnm]
            for r_test in (4, 5, 6, 7):
                rnb, rnr = v.play1(rseq, r_test)
                lseq = get_move_seq(rnb, 0, lmv)
                lnb, lnr = v.play1(lseq, rnr)
                tot_d = r_test - lnr
                assert tot_d in (1, 2)
                lh = compact_heights(lnb)
                assert lh is not None and canon_hs(lh) in CORE9_CANON
                if tot_d == 2:
                    assert canon_hs(lh) in CORE9_D2_ALLOWED
                    d2_seen.add(canon_hs(lh))
    assert d2_seen == CORE9_D2_ALLOWED

    # Verify exact Z_2^2 cube flip law on {(a, 2, 0, b, 0) : a, b in {0, 2}}
    for a in (0, 2):
        for b_val in (0, 2):
            hs = (a, 2, 0, b_val, 0)
            bd = v.packed1(hs)
            # H1 -> V4 flips b -> 2 - b (d=1)
            r1, nr1 = v.play1(get_move_seq(bd, 1, "H1"), 4)
            l1, nl1 = v.play1(get_move_seq(r1, 0, "V4"), nr1)
            assert nl1 == 3 and compact_heights(l1) == (a, 2, 0, 2 - b_val, 0)
            # H2 -> V1 flips a -> 2 - a (d=1)
            r2, nr2 = v.play1(get_move_seq(bd, 1, "H2"), 4)
            l2, nl2 = v.play1(get_move_seq(r2, 0, "V1"), nr2)
            assert nl2 == 3 and compact_heights(l2) == (2 - a, 2, 0, b_val, 0)

    # Verify universal opening 00000 + S1 -> (2,2,0,0,0) for all r >= 2
    b0 = v.packed1((0, 0, 0, 0, 0))
    open_seq = get_move_seq(b0, 0, "S1")
    open_nb, open_nr = v.play1(open_seq, 2)
    assert open_nr == 2 and compact_heights(open_nb) == (2, 2, 0, 0, 0)
    assert (2, 2, 0, 0, 0) in CORE9_RGE4 and (2, 2, 0, 0, 0) in LAYER_R3 and (2, 2, 0, 0, 0) in LAYER_R2

    log(f"  [r>=4 core C_9] 9/9 low-compact boards ({core_moves} R-moves, 0 height-3 boards, "
        f"d=2 targets={sorted(d2_seen)}) verified for r=4..7 (0 errors)")
    log("  [Z_2^2 even cube law] {(a,2,0,b,0) : a,b in {0,2}}: H1:V4 flips b, H2:V1 flips a (4/4 verified)")
    log("  [Universal opening] 00000 + S1 -> (2,2,0,0,0) in C_9 (valid for ALL r >= 2; V3 at r=1)")
    log("  [Total self-contained proof size] 9 (r>=4) + 9 (r=3) + 9 (r=2) + 6 (r=1 non-bin) = 33 rows "
        "(0 r=0 rows, 0 B1@1 rows, 0 external strategy tables, 0 minimax dependencies)")
    log()
    log(f"ALL CHECKS PASSED in {time.time() - t0:.2f}s (0 mismatches, 0 errors).")

    out_path = os.path.join(ROOT, "results", "five-empty-level-a.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
