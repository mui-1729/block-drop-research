"""Exact Sprague-Grundy (SG) value and period verification for 3x3, 4x4, and 5x5 impartial boards.

Run from the repository root:
    python -B verification/verify_impartial_square_sg_345.py

Outputs:
    results/impartial-square-sg-345.txt
    results/impartial-square-sg-345.json
"""
from collections import Counter
import hashlib
import json
from pathlib import Path


def proper_divisors(n):
    return [d for d in range(1, n) if n % d == 0]


def solve_size(n, max_r, raw_check_max_r):
    def top(x):
        return x.bit_length()

    def low(h):
        return (1 << h) - 1

    def clear(b):
        d = [0] * n
        for i, x in enumerate(b):
            y = x & (x >> 1) & (x >> 2) & (x >> 3)
            d[i] |= y | (y << 1) | (y << 2) | (y << 3)
        for i in range(n - 3):
            y = b[i] & b[i + 1] & b[i + 2] & b[i + 3]
            for j in range(i, i + 4):
                d[j] |= y
        if any(d):
            return tuple(low((x & ~di).bit_count()) for x, di in zip(b, d))
        return None

    def canon(b):
        rb = b[::-1]
        return b if b <= rb else rb

    moves_mem = {}

    def get_moves(b):
        if b in moves_mem:
            return moves_mem[b]
        out = set()
        for w, h in ((1, 3), (3, 1), (2, 2)):
            for i in range(n - w + 1):
                y = max(top(b[j]) for j in range(i, i + w))
                if y + h > n:
                    continue
                c = list(b)
                m = low(h) << y
                for j in range(i, i + w):
                    c[j] |= m
                c = tuple(c)
                seq = [canon(c)]
                cur = c
                while True:
                    p = clear(cur)
                    if p is None:
                        break
                    cur = p
                    seq.append(canon(cur))
                out.add(tuple(seq))
        moves_mem[b] = tuple(sorted(out))
        return moves_mem[b]

    empty = (0,) * n
    states = {empty}
    stack = [empty]
    max_clears = 0
    while stack:
        b = stack.pop()
        for seq in get_moves(b):
            if len(seq) - 1 > max_clears:
                max_clears = len(seq) - 1
            s = seq[-1]
            if s not in states:
                states.add(s)
                stack.append(s)

    states = sorted(states, key=lambda b: (-sum(x.bit_count() for x in b), b))
    idx = {b: i for i, b in enumerate(states)}
    sym_count = sum(1 for b in states if b == b[::-1])
    unmirrored_count = 2 * len(states) - sym_count

    r0_mem = {}

    def sg_r0(tops):
        rt = tops[::-1]
        if rt < tops:
            tops = rt
        if tops in r0_mem:
            return r0_mem[tops]
        seen = 0
        for w, h in ((1, 3), (3, 1), (2, 2)):
            for i in range(n - w + 1):
                y = max(tops[i:i + w])
                if y + h > n:
                    continue
                nt = tops[:i] + (y + h,) * w + tops[i + w:]
                seen |= 1 << sg_r0(nt)
        m = (~seen & (seen + 1)).bit_length() - 1
        r0_mem[tops] = m
        return m

    c0 = [[] for _ in states]
    c1 = [[] for _ in states]
    c2 = [[] for _ in states]
    r1_extra = [[] for _ in states]
    for i, b in enumerate(states):
        for seq in get_moves(b):
            if len(seq) == 1:
                c0[i].append(idx[seq[0]])
            elif len(seq) == 2:
                c1[i].append(idx[seq[1]])
            elif len(seq) == 3:
                c2[i].append(idx[seq[2]])
                r1_extra[i].append(sg_r0(tuple(top(x) for x in seq[1])))
            else:
                raise RuntimeError(f"Unexpected cascade length {len(seq)} on {n}x{n}")

    L0 = bytes(sg_r0(tuple(top(x) for x in b)) for b in states)
    layers = [L0]
    seen_pairs = {}
    closure = None
    for r in range(1, max_r + 1):
        cur = bytearray(len(states))
        p1 = layers[r - 1]
        p2 = layers[r - 2] if r >= 2 else None
        for i in range(len(states)):
            mask = 0
            for j in c0[i]:
                mask |= 1 << cur[j]
            for j in c1[i]:
                mask |= 1 << p1[j]
            if r >= 2:
                for j in c2[i]:
                    mask |= 1 << p2[j]
            else:
                for v in r1_extra[i]:
                    mask |= 1 << v
            cur[i] = (~mask & (mask + 1)).bit_length() - 1
        Lb = bytes(cur)
        layers.append(Lb)
        if max_clears == 0:
            if Lb == layers[0]:
                closure = (0, 1, 1)
                break
        elif r >= 2:
            pair = (layers[r - 1], Lb)
            if pair in seen_pairs:
                r0_prev = seen_pairs[pair] - 1
                r0_cur = r - 1
                closure = (r0_prev, r0_cur, r0_cur - r0_prev)
                break
            seen_pairs[pair] = r

    assert closure is not None, f"No 2-layer SG period closure found for {n}x{n} up to r={max_r}"
    table_start, table_repeat, period = closure

    # Verify exact 2-layer closure (or 1-layer for max_clears==0)
    if max_clears == 0:
        assert layers[table_start] == layers[table_repeat]
        sha_closure = hashlib.sha256(layers[table_start]).hexdigest()
    else:
        assert layers[table_start] == layers[table_repeat]
        assert layers[table_start + 1] == layers[table_repeat + 1]
        sha_closure = hashlib.sha256(layers[table_start] + layers[table_start + 1]).hexdigest()

    ei = idx[empty]
    esg = [L[ei] for L in layers]
    max_sg = max(max(L) for L in layers)

    # Verify minimality of period on both empty board and full table (modulo proved period on [table_start, table_repeat))
    divs = proper_divisors(period)
    for d in divs:
        assert any(
            esg[r] != esg[table_start + (r - table_start + d) % period]
            for r in range(table_start, table_repeat)
        ), f"Empty SG on {n}x{n} has smaller period {d}!"
        assert any(
            layers[r] != layers[table_start + (r - table_start + d) % period]
            for r in range(table_start, table_repeat)
        ), f"Full table SG on {n}x{n} has smaller period {d}!"

    # Find exact earliest start of empty SG period
    empty_start = table_start
    while empty_start > 0 and esg[empty_start - 1] == esg[empty_start - 1 + period]:
        empty_start -= 1
    if empty_start > 0:
        assert esg[empty_start - 1] != esg[empty_start - 1 + period]

    # Independent raw-board SG recursion cross-check
    raw_mem = {}

    def sg_raw(b, rem):
        b = canon(b)
        k = (b, rem)
        if k in raw_mem:
            return raw_mem[k]
        seen = set()
        for w, h in ((1, 3), (3, 1), (2, 2)):
            for i in range(n - w + 1):
                y = max(top(b[j]) for j in range(i, i + w))
                if y + h > n:
                    continue
                c = list(b)
                m = low(h) << y
                for j in range(i, i + w):
                    c[j] |= m
                cur_b, cur_r = tuple(c), rem
                while cur_r > 0:
                    p = clear(cur_b)
                    if p is None:
                        break
                    cur_b, cur_r = p, cur_r - 1
                seen.add(sg_raw(cur_b, cur_r))
        val = 0
        while val in seen:
            val += 1
        raw_mem[k] = val
        return val

    for r in range(raw_check_max_r + 1):
        expected = esg[r] if r < len(esg) else esg[empty_start + (r - empty_start) % period]
        assert expected == sg_raw(empty, r), f"Raw SG mismatch on {n}x{n} at r={r}"

    # P/N (zero vs nonzero) analysis
    pn_layers = [bytes(1 if v > 0 else 0 for v in L) for L in layers]
    pn_empty = [1 if v > 0 else 0 for v in esg]
    pn_period = period
    for d in divs:
        if all(
            pn_layers[r] == pn_layers[table_start + (r - table_start + d) % period]
            for r in range(table_start, table_repeat)
        ):
            pn_period = d
            break
    pn_table_start = table_start
    while pn_table_start > 0 and pn_layers[pn_table_start - 1] == pn_layers[pn_table_start - 1 + pn_period]:
        pn_table_start -= 1
    pn_empty_start = table_start
    while pn_empty_start > 0 and pn_empty[pn_empty_start - 1] == pn_empty[pn_empty_start - 1 + pn_period]:
        pn_empty_start -= 1

    # Extra structural stats
    half_period_stats = None
    if period % 2 == 0 and pn_period == period // 2:
        half = period // 2
        st_half = sum(
            1
            for i in range(len(states))
            if all(layers[r][i] == layers[r + half][i] for r in range(table_start, table_start + half))
        )
        empty_diffs = [
            (r, esg[r], esg[r + half])
            for r in range(empty_start, empty_start + half)
            if esg[r] != esg[r + half]
        ]
        half_period_stats = {
            "half_period": half,
            "states_with_half_period": st_half,
            "states_strictly_full_period": len(states) - st_half,
            "empty_diffs": empty_diffs,
        }

    cycle_vals = esg[empty_start:empty_start + period]
    cycle_dist = sorted(Counter(cycle_vals).items())

    three_table = None
    if n == 3:
        three_table = []
        for i, b in enumerate(states):
            opts = sorted({layers[0][j] for j in c0[i]})
            three_table.append(
                {
                    "board": list(b),
                    "heights": [top(x) for x in b],
                    "sg": layers[0][i],
                    "option_sgs": opts,
                }
            )

    return {
        "n": n,
        "mirror_states": len(states),
        "unmirrored_states": unmirrored_count,
        "symmetric_states": sym_count,
        "max_clears_per_move": max_clears,
        "max_sg": max_sg,
        "period": period,
        "table_start": table_start,
        "table_repeat": table_repeat,
        "empty_start": empty_start,
        "proper_divisors_excluded": divs,
        "raw_check_max_r": raw_check_max_r,
        "closure_sha256": sha_closure,
        "pn_period": pn_period,
        "pn_table_start": pn_table_start,
        "pn_empty_start": pn_empty_start,
        "pn_cycle_N": sum(1 for v in cycle_vals[:pn_period] if v > 0),
        "pn_cycle_P": sum(1 for v in cycle_vals[:pn_period] if v == 0),
        "empty_preperiod": esg[:empty_start],
        "empty_cycle": cycle_vals,
        "cycle_sg_distribution": cycle_dist,
        "half_period_stats": half_period_stats,
        "three_table": three_table,
    }


def main():
    r3 = solve_size(3, 10, 6)
    r4 = solve_size(4, 200, 12)
    r5 = solve_size(5, 2500, 5)

    # Strict assertions matching exact theorem statements
    assert r3["mirror_states"] == 12 and r3["unmirrored_states"] == 2 * r3["mirror_states"] - r3["symmetric_states"]
    assert r3["period"] == 1 and r3["empty_start"] == 0 and r3["empty_cycle"] == [3] and r3["max_sg"] == 3

    assert r4["mirror_states"] == 231 and r4["unmirrored_states"] == 455
    assert r4["period"] == 66 and r4["table_start"] == 52 and r4["table_repeat"] == 118
    assert r4["empty_start"] == 42 and r4["max_sg"] == 7
    assert r4["pn_period"] == 33 and r4["pn_empty_start"] == 14

    assert r5["mirror_states"] == 2029 and r5["unmirrored_states"] == 3993
    assert r5["period"] == 930 and r5["table_start"] == 910 and r5["table_repeat"] == 1840
    assert r5["empty_start"] == 877 and r5["max_sg"] == 9
    assert r5["pn_period"] == 930 and r5["pn_empty_start"] == 337 and r5["pn_table_start"] == 365
    assert r5["pn_cycle_N"] == 505 and r5["pn_cycle_P"] == 425

    lines = [
        "Impartial Square Sprague-Grundy (SG) Verification Certificate (3x3, 4x4, 5x5)",
        "==============================================================================",
        "",
    ]
    for res in (r3, r4, r5):
        n = res["n"]
        lines.append(f"[{n}x{n} Impartial]")
        lines.append(
            f"  Reachable stable states: {res['mirror_states']} mirror-canonical "
            f"({res['unmirrored_states']} un-mirrored, {res['symmetric_states']} symmetric)"
        )
        lines.append(f"  Max clears/move: {res['max_clears_per_move']}, Max SG across all states & r>=0: {res['max_sg']}")
        lines.append(
            f"  SG minimal period: {res['period']} "
            f"(empty starts r={res['empty_start']}, full table 2-layer closure r={res['table_start']} -> {res['table_repeat']})"
        )
        lines.append(f"  Proper divisors excluded (both empty & full table): {res['proper_divisors_excluded']}")
        lines.append(f"  Closure table SHA-256: {res['closure_sha256']}")
        lines.append(
            f"  P/N minimal period: {res['pn_period']} "
            f"(empty starts r={res['pn_empty_start']}, full table starts r={res['pn_table_start']}, "
            f"per-cycle N={res['pn_cycle_N']}, P={res['pn_cycle_P']})"
        )
        lines.append(f"  Raw-board independent SG cross-check: r=0..{res['raw_check_max_r']} (0 mismatches)")
        lines.append(f"  Empty cycle SG distribution: {res['cycle_sg_distribution']}")
        if res["half_period_stats"]:
            hs = res["half_period_stats"]
            lines.append(
                f"  Period-doubling vs half-period {hs['half_period']}: "
                f"{hs['states_with_half_period']} states have period {hs['half_period']}, "
                f"{hs['states_strictly_full_period']} states strictly period {res['period']}"
            )
            lines.append(f"  Empty-board diffs (r, SG(r), SG(r+{hs['half_period']})): {hs['empty_diffs']}")
        if res["three_table"]:
            lines.append("  Complete 12-state 3x3 table (heights -> SG, option SGs):")
            for row in res["three_table"]:
                lines.append(f"    board={row['board']} heights={row['heights']} -> SG={row['sg']} opts={row['option_sgs']}")
        lines.append("")

    out_txt = Path("results/impartial-square-sg-345.txt")
    out_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    json_payload = {
        "description": "Exact Sprague-Grundy (SG) lookup tables for empty 3x3, 4x4, and 5x5 impartial boards for all r >= 0.",
        "sizes": {
            str(res["n"]): {
                "mirror_states": res["mirror_states"],
                "unmirrored_states": res["unmirrored_states"],
                "max_sg": res["max_sg"],
                "period": res["period"],
                "empty_start": res["empty_start"],
                "table_start": res["table_start"],
                "table_repeat": res["table_repeat"],
                "pn_period": res["pn_period"],
                "pn_empty_start": res["pn_empty_start"],
                "pn_table_start": res["pn_table_start"],
                "closure_sha256": res["closure_sha256"],
                "preperiod": res["empty_preperiod"],
                "cycle": res["empty_cycle"],
            }
            for res in (r3, r4, r5)
        },
    }
    out_json = Path("results/impartial-square-sg-345.json")
    out_json.write_text(json.dumps(json_payload, separators=(",", ":")), encoding="utf-8")

    print("\n".join(lines))
    print(f"Wrote {out_txt} and {out_json} ({out_json.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
