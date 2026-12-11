"""Finite discovery data for uniform width-four states (r=0).

This is a conjecture-discovery computation, NOT a proof of the
period-five formula. The recursion computes the exact minimum worst-case
number of left S moves needed to answer every right move.
"""
from functools import lru_cache
from math import inf

def moves(x, right):
    widths = (2, 3) if right else (1, 2)
    for w in widths:
        for i in range(len(x)-w+1):
            h = min(x[i:i+w]) - (4-w)
            if h >= 0:
                yield w, x[:i] + (h,)*w + x[i+w:]

@lru_cache(None)
def F(x):
    """Right to move; inf means no finite-S winning response strategy."""
    worst = 0
    for _, y in moves(x, True):
        best = inf
        for w, z in moves(y, False):
            best = min(best, int(w == 2) + F(z))
        worst = max(worst, best)
    return worst

def main():
    observed = []
    for h in range(4, 51):
        value = F((h,)*4)
        conjectured = 1 if h % 5 in (0, 4) else 2
        observed.append((h, value, conjectured))
        assert value == conjectured, (h, value, conjectured)
    print("h, exact_minimax_cost, conjectured_cost")
    for row in observed:
        print(*row, sep=",")
    print("PASS: 47 uniform heights; this is finite evidence only.")

if __name__ == "__main__":
    main()
