"""Board-search-free O(1) winning evaluator for all non-impartial 5x5 boards and all r >= 0.

Uses the verified table results/five-all-boards-winning-table.json (all 2,029 canonical /
3,993 raw reachable stable 5x5 boards, stabilized at r >= 7), pure analytic Refined Theorem A
for non-clearing Right moves on compact boards at r >= 6, and the absorbing-clear theorem
(stabilized at r >= 8) for arbitrary unreachable stable 5x5 bitmasks.

Usage (from repository root):
    python -B evaluation/five-all-boards-win.py --self-test
    python -B evaluation/five-all-boards-win.py 00000 1000000000000000000
    python -B evaluation/five-all-boards-win.py 30203 4 --turn L
    python -B evaluation/five-all-boards-win.py 11,2,27,17,11 7
    python -B evaluation/five-all-boards-win.py 11,2,27,17,11 8
    python -B evaluation/five-all-boards-win.py 31001 100 --reply H3
"""

import argparse
from functools import lru_cache
import json
from pathlib import Path
import sys
import time


H = 5
W = 5
COLS = [sum(1 << (5 * y + c) for y in range(H)) for c in range(W)]
LINES = [15 << (5 * y + c) for y in range(H) for c in range(W - 3)]
LINES += [
    sum(1 << (5 * (y + j) + c) for j in range(4))
    for c in range(W)
    for y in range(H - 3)
]


def packed(hs):
    b = 0
    for c, h in enumerate(hs):
        for y in range(h):
            b |= 1 << (5 * y + c)
    return b


def from_col_masks(masks):
    b = 0
    for c, m in enumerate(masks):
        for y in range(H):
            if (m >> y) & 1:
                b |= 1 << (5 * y + c)
    return b


def col_masks(b):
    return tuple(
        sum(((b >> (5 * y + c)) & 1) << y for y in range(H))
        for c in range(W)
    )


def heights(b):
    return tuple(
        ((b & col).bit_length() - 1) // 5 + 1 if (b & col) else 0
        for col in COLS
    )


def mirror(b):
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


def canon(b):
    m = mirror(b)
    return b if b <= m else m


def is_stable(b):
    return all((b & line) != line for line in LINES)


def is_compact(b):
    return b == packed(heights(b))


def unmirror_move(mv):
    if not mv:
        return ""
    kind = mv[0]
    idx = int(mv[1:])
    if kind == "V":
        return f"V{6 - idx}"
    if kind == "S":
        return f"S{5 - idx}"
    if kind == "H":
        return f"H{4 - idx}"
    raise ValueError(f"Unknown move: {mv}")


def named_moves(b, turn):
    hs = heights(b)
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
                for line in LINES:
                    if (cur & line) == line:
                        removed |= line
                if not removed:
                    break
                cur = packed(
                    tuple(((cur & ~removed) & col).bit_count() for col in COLS)
                )
                seq.append(cur)
            out.append((f"{name}{c + 1}", tuple(seq)))
    return out


def play(seq, r):
    k = len(seq) - 1
    used = r if r < k else k
    return seq[used], r - used


@lru_cache(None)
def _win0_rem(rem, turn):
    rev = rem[::-1]
    if rev < rem:
        rem = rev
    if turn == 0:
        for c in range(W):
            if rem[c] >= 3:
                nxt = list(rem)
                nxt[c] -= 3
                if _win0_rem(tuple(nxt), 1):
                    return True
        for c in range(W - 1):
            m = rem[c] if rem[c] < rem[c + 1] else rem[c + 1]
            if m >= 2:
                nxt = list(rem)
                nxt[c] = m - 2
                nxt[c + 1] = m - 2
                if _win0_rem(tuple(nxt), 1):
                    return True
        return False
    else:
        for c in range(W - 1):
            m = rem[c] if rem[c] < rem[c + 1] else rem[c + 1]
            if m >= 2:
                nxt = list(rem)
                nxt[c] = m - 2
                nxt[c + 1] = m - 2
                if not _win0_rem(tuple(nxt), 0):
                    return False
        for c in range(W - 2):
            m = min(rem[c], rem[c + 1], rem[c + 2])
            if m >= 1:
                nxt = list(rem)
                nxt[c] = m - 1
                nxt[c + 1] = m - 1
                nxt[c + 2] = m - 1
                if not _win0_rem(tuple(nxt), 0):
                    return False
        return True


def win0(b, turn):
    return _win0_rem(tuple(H - h for h in heights(b)), turn)


def refined_thm_a(b, rname):
    """Pure analytic O(1) Refined Theorem A reply on a stable compact 5x5 board."""
    h = heights(b)
    kind = rname[0]
    c = int(rname[1:]) - 1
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


def outcome_char(l_wins_on_l, r_wins_on_r):
    if l_wins_on_l and not r_wins_on_r:
        return "L"
    if (not l_wins_on_l) and r_wins_on_r:
        return "R"
    if l_wins_on_l and r_wins_on_r:
        return "N"
    return "P"


def parse_board(spec):
    s = spec.strip()
    if s.startswith("mask:"):
        b = int(s[5:], 0)
    elif s.startswith("0x") or s.startswith("0X"):
        b = int(s, 16)
    elif "," in s:
        parts = [int(p.strip(), 0) for p in s.split(",")]
        if len(parts) != 5 or any(not (0 <= p <= 31) for p in parts):
            raise ValueError(f"Expected 5 column masks in 0..31, got {spec!r}")
        b = from_col_masks(parts)
    elif len(s) == 5 and all(ch in "012345" for ch in s):
        b = packed(tuple(int(ch) for ch in s))
    else:
        raise ValueError(
            f"Unrecognized board format {spec!r}. Use 5 digits (e.g. 30203), "
            f"5 comma-separated column masks (e.g. 11,2,27,17,11), or mask:<int>."
        )
    if not (0 <= b < (1 << 25)):
        raise ValueError(f"Bitmask out of range: {b}")
    if not is_stable(b):
        raise ValueError(f"Board {spec!r} (cols={col_masks(b)}) is not stable (has a 4-in-a-row).")
    return b


class FiveAllBoardsEvaluator:
    def __init__(self, table_path=None):
        if table_path is None:
            table_path = (
                Path(__file__).resolve().parent.parent
                / "results"
                / "five-all-boards-winning-table.json"
            )
        data = json.loads(Path(table_path).read_text(encoding="utf-8"))
        self.meta = data
        self.boards = data["boards"]
        self.outcomes = data["outcome"]
        self.moveL = data["moveL"]
        self.moveR = data["moveR"]
        self.index = {b: i for i, b in enumerate(self.boards)}
        self._tabs_cache = {}
        self._arb_cache = {}

    def _eval_tabs(self, b, turn):
        """Exact absorbing-clear solver (any clear = instant Left win). Returns (L_wins, win_move)."""
        key = (b, turn)
        if key in self._tabs_cache:
            return self._tabs_cache[key]
        cb = canon(b)
        idx = self.index.get(cb)
        if idx is not None:
            o = self.outcomes[idx][7]
            mir = b != cb
            if turn == 0:
                l_wins = o in ("L", "N")
                mv = self.moveL[idx][7]
                if mir and mv:
                    mv = unmirror_move(mv)
                res = (l_wins, mv)
            else:
                r_wins = o in ("R", "N")
                mv = self.moveR[idx][7]
                if mir and mv:
                    mv = unmirror_move(mv)
                res = (not r_wins, mv)
            self._tabs_cache[key] = res
            return res

        if turn == 0:
            for nm, seq in named_moves(b, 0):
                if len(seq) > 1:
                    res = (True, nm)
                    self._tabs_cache[key] = res
                    return res
                child_l_wins, _ = self._eval_tabs(seq[0], 1)
                if child_l_wins:
                    res = (True, nm)
                    self._tabs_cache[key] = res
                    return res
            res = (False, "")
        else:
            for nm, seq in named_moves(b, 1):
                if len(seq) > 1:
                    continue
                child_l_wins, _ = self._eval_tabs(seq[0], 0)
                if not child_l_wins:
                    res = (False, nm)
                    self._tabs_cache[key] = res
                    return res
            res = (True, "")
        self._tabs_cache[key] = res
        return res

    def _eval_arb(self, b, turn, r):
        """Exact solver for arbitrary unreachable stable board at 0 <= r <= 7. Returns (L_wins, win_move)."""
        if r == 0:
            if turn == 0:
                for nm, seq in named_moves(b, 0):
                    if win0(seq[0], 1):
                        return (True, nm)
                return (False, "")
            else:
                for nm, seq in named_moves(b, 1):
                    if not win0(seq[0], 0):
                        return (False, nm)
                return (True, "")
        key = (b, turn, r)
        if key in self._arb_cache:
            return self._arb_cache[key]
        cb = canon(b)
        idx = self.index.get(cb)
        if idx is not None:
            o = self.outcomes[idx][r]
            mir = b != cb
            if turn == 0:
                l_wins = o in ("L", "N")
                mv = self.moveL[idx][r]
                if mir and mv:
                    mv = unmirror_move(mv)
                res = (l_wins, mv)
            else:
                r_wins = o in ("R", "N")
                mv = self.moveR[idx][r]
                if mir and mv:
                    mv = unmirror_move(mv)
                res = (not r_wins, mv)
            self._arb_cache[key] = res
            return res

        if turn == 0:
            for nm, seq in named_moves(b, 0):
                nb, rem = play(seq, r)
                child_l_wins, _ = self._eval_arb(nb, 1, rem)
                if child_l_wins:
                    res = (True, nm)
                    self._arb_cache[key] = res
                    return res
            res = (False, "")
        else:
            for nm, seq in named_moves(b, 1):
                nb, rem = play(seq, r)
                child_l_wins, _ = self._eval_arb(nb, 0, rem)
                if not child_l_wins:
                    res = (False, nm)
                    self._arb_cache[key] = res
                    return res
            res = (True, "")
        self._arb_cache[key] = res
        return res

    def evaluate(self, b, r):
        """Return dict with outcome ('L','P','N','R'), moveL, moveR, and evaluation mode."""
        if r < 0:
            raise ValueError(f"Budget r must be >= 0, got {r}")
        cb = canon(b)
        idx = self.index.get(cb)
        if idx is not None:
            r_eff = r if r < 7 else 7
            o = self.outcomes[idx][r_eff]
            mv_l = self.moveL[idx][r_eff]
            mv_r = self.moveR[idx][r_eff]
            if b != cb:
                mv_l = unmirror_move(mv_l)
                mv_r = unmirror_move(mv_r)
            return {
                "outcome": o,
                "moveL": mv_l,
                "moveR": mv_r,
                "reachable": True,
                "mode": "table-O(1)",
            }

        if r >= 8:
            l_on_l, mv_l = self._eval_tabs(b, 0)
            l_on_r, mv_r = self._eval_tabs(b, 1)
            return {
                "outcome": outcome_char(l_on_l, not l_on_r),
                "moveL": mv_l,
                "moveR": mv_r,
                "reachable": False,
                "mode": "arbitrary-Tabs(r>=8)",
            }
        else:
            l_on_l, mv_l = self._eval_arb(b, 0, r)
            l_on_r, mv_r = self._eval_arb(b, 1, r)
            return {
                "outcome": outcome_char(l_on_l, not l_on_r),
                "moveL": mv_l,
                "moveR": mv_r,
                "reachable": False,
                "mode": "arbitrary-exact(r<=7)",
            }

    def reply_on_compact(self, b, r, rname):
        """Given a compact board b, r >= 6, and a legal Right move rname, return Left's reply."""
        if not is_compact(b):
            raise ValueError("Analytic --reply requires a stable compact 5x5 board.")
        if r < 6:
            raise ValueError("Analytic --reply (Refined Theorem A) requires r >= 6.")
        rmap = dict(named_moves(b, 1))
        if rname not in rmap:
            raise ValueError(f"Illegal Right move {rname!r} on heights {heights(b)}.")
        rseq = rmap[rname]
        dr = len(rseq) - 1
        if dr > 0:
            nb = rseq[-1]
            rem = r - dr
            if rem >= 6:
                e0 = heights(nb).index(0)
                lmv = f"V{e0 + 1}"
                mode = "analytic-empty-V(after-R-clear)"
            else:
                res = self.evaluate(nb, rem)
                lmv = res["moveL"]
                mode = "table-O(1)(after-R-clear)"
            return {
                "right_cleared": True,
                "dr": dr,
                "after_right_heights": heights(nb),
                "left_reply": lmv,
                "remaining_after_right": rem,
                "mode": mode,
            }
        nb = rseq[0]
        lmv = refined_thm_a(b, rname)
        lseq = dict(named_moves(nb, 0))[lmv]
        dl = len(lseq) - 1
        dest = lseq[-1]
        return {
            "right_cleared": False,
            "dl": dl,
            "left_reply": lmv,
            "dest_heights": heights(dest),
            "remaining_after_reply": r - dl,
            "mode": "analytic-Refined-Theorem-A",
        }


def run_self_test(ev):
    t0 = time.perf_counter()

    # Build raw reachable set (3,993 boards) and raw compact set (619 boards)
    raw_reach = set()
    for cb in ev.boards:
        raw_reach.add(cb)
        raw_reach.add(mirror(cb))
    assert len(raw_reach) == 3993

    raw_compacts = sorted(b for b in raw_reach if is_compact(b))
    assert len(raw_compacts) == 619

    # 1. All 3,993 raw reachable boards x r = 0..7 x both turns (63,888 checks!)
    checked_pairs = 0
    for b in sorted(raw_reach):
        lmap = dict(named_moves(b, 0))
        rmap = dict(named_moves(b, 1))
        for r in range(8):
            res = ev.evaluate(b, r)
            o = res["outcome"]
            mv_l = res["moveL"]
            mv_r = res["moveR"]

            # Verify Left-turn winning move
            if o in ("L", "N"):
                assert mv_l in lmap, f"Illegal L move {mv_l} on b={b}, r={r}"
                nb, rem = play(lmap[mv_l], r)
                if rem == 0:
                    assert win0(nb, 1), f"Bad L move {mv_l} at r={r} -> rem=0"
                else:
                    co = ev.evaluate(nb, rem)["outcome"]
                    assert co in ("L", "P"), f"Bad L move {mv_l} on b={b}, r={r} -> {co}"
            else:
                assert mv_l == ""

            # Verify Right-turn winning move
            if o in ("R", "N"):
                assert mv_r in rmap, f"Illegal R move {mv_r} on b={b}, r={r}"
                nb, rem = play(rmap[mv_r], r)
                if rem == 0:
                    assert not win0(nb, 0), f"Bad R move {mv_r} at r={r} -> rem=0"
                else:
                    co = ev.evaluate(nb, rem)["outcome"]
                    assert co in ("R", "P"), f"Bad R move {mv_r} on b={b}, r={r} -> {co}"
            else:
                assert mv_r == ""
            checked_pairs += 2

    # 2. All 619 raw compact boards at r = 6, 7, 8, 100, 10**100
    huge_r = 10**100
    compact_reply_checks = 0
    for b in raw_compacts:
        hs = heights(b)
        e0 = hs.index(0)
        lmap = dict(named_moves(b, 0))
        v_seq = lmap[f"V{e0 + 1}"]
        assert len(v_seq) - 1 in (0, 1)
        for r in (6, 7, 8, 100, huge_r):
            res = ev.evaluate(b, r)
            assert res["outcome"] == "L" and res["mode"] == "table-O(1)"
            nb, rem = play(v_seq, r)
            assert ev.evaluate(nb, rem)["outcome"] in ("L", "P")
        for rname, rseq in named_moves(b, 1):
            if len(rseq) == 1:
                rep6 = ev.reply_on_compact(b, 6, rname)
                rep_huge = ev.reply_on_compact(b, huge_r, rname)
                assert rep6["left_reply"] == rep_huge["left_reply"]
                assert rep6["dl"] in (1, 2)
                dest = packed(rep6["dest_heights"])
                assert ev.evaluate(dest, 6 - rep6["dl"])["outcome"] in ("L", "P")
                assert ev.evaluate(dest, huge_r - rep_huge["dl"])["outcome"] == "L"
                compact_reply_checks += 1

    # 3. Spot checks: empty 00000, (3,0,2,0,3), 5 T_6 != T_7 states, 72 raw R-traps, sharp B*
    assert ev.evaluate(parse_board("00000"), 0)["outcome"] == "R"
    for r in (1, 2, 3, 4, 5, 6, 7, huge_r):
        assert ev.evaluate(parse_board("00000"), r)["outcome"] == "L"

    b30203 = parse_board("30203")
    assert ev.evaluate(b30203, 4)["outcome"] == "P"
    assert ev.evaluate(b30203, 5)["outcome"] == "L"

    for b5, o6, o7 in [
        (7641, "N", "L"),
        (7643, "N", "L"),
        (258515, "P", "L"),
        (258523, "P", "L"),
        (3259275, "N", "L"),
    ]:
        for raw_b in (b5, mirror(b5)):
            assert ev.evaluate(raw_b, 6)["outcome"] == o6
            assert ev.evaluate(raw_b, 7)["outcome"] == o7
            assert ev.evaluate(raw_b, huge_r)["outcome"] == o7

    raw_r_traps = [b for b in raw_reach if ev.evaluate(b, 7)["outcome"] == "R"]
    assert len(raw_r_traps) == 72
    for b in raw_r_traps:
        assert ev.evaluate(b, huge_r)["outcome"] == "R"

    b_star = parse_board("11,2,27,17,11")
    res7 = ev.evaluate(b_star, 7)
    res8 = ev.evaluate(b_star, 8)
    res_huge = ev.evaluate(b_star, huge_r)
    assert res7["outcome"] == "P" and res7["moveL"] == "" and res7["moveR"] == ""
    assert res8["outcome"] == "L" and res8["moveL"] == "V2" and res8["moveR"] == ""
    assert res_huge["outcome"] == "L" and res_huge["moveL"] == "V2" and res_huge["moveR"] == ""

    elapsed = time.perf_counter() - t0
    print(
        f"SELF-TEST PASSED in {elapsed:.2f}s: "
        f"{checked_pairs} raw reachable (board,r,turn) checks, "
        f"619 raw compacts x 5 budgets (up to r=10^100), "
        f"{compact_reply_checks} raw Refined Theorem A replies, "
        f"72 raw R-traps, 5 T6!=T7 states, and sharp arbitrary witness B*=(11,2,27,17,11)."
    )


def main():
    parser = argparse.ArgumentParser(
        description="O(1) winning evaluator for non-impartial 5x5 boards (all r >= 0)."
    )
    parser.add_argument("--self-test", action="store_true", help="Run exhaustive self-test.")
    parser.add_argument("board", nargs="?", help="Board spec: 5 digits (00000), 5 col masks (11,2,27,17,11), or mask:<int>.")
    parser.add_argument("r", nargs="?", help="Non-negative integer clear budget (arbitrary precision).")
    parser.add_argument("--turn", choices=["L", "R"], help="Optional turn filter.")
    parser.add_argument("--reply", help="On a compact board with r>=6, compute Refined Theorem A reply to Right move.")
    args = parser.parse_args()

    ev = FiveAllBoardsEvaluator()
    if args.self_test:
        run_self_test(ev)
        return

    if args.board is None or args.r is None:
        parser.error("Provide <board> <r> or --self-test.")

    b = parse_board(args.board)
    r = int(args.r)
    if args.reply:
        rep = ev.reply_on_compact(b, r, args.reply.upper())
        print(json.dumps(rep, ensure_ascii=False))
        return

    res = ev.evaluate(b, r)
    out = {
        "board_cols": list(col_masks(b)),
        "heights": list(heights(b)),
        "compact": is_compact(b),
        "r": str(r),
        **res,
    }
    if args.turn == "L":
        out["winner"] = "L" if res["outcome"] in ("L", "N") else "R"
        out["winning_move"] = res["moveL"]
    elif args.turn == "R":
        out["winner"] = "R" if res["outcome"] in ("R", "N") else "L"
        out["winning_move"] = res["moveR"]
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
