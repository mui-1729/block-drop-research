"""Finite sanity check for the adjacent-height-four-pair theorem.

Analytic proof: proofs/width-four-adjacent-four-pair.md.
Checks 4,107 states (with possible duplicates across the three pair positions).
"""
from functools import lru_cache
from itertools import product
from math import inf

def moves(x, right):
    specs = (("S", 2), ("H", 3)) if right else (("V", 1), ("S", 2))
    for name, width in specs:
        for i in range(len(x)-width+1):
            h = min(x[i:i+width]) - (4-width)
            if h >= 0:
                yield name, x[:i] + (h,)*width + x[i+width:]

@lru_cache(None)
def exact_cost(x):
    return max((
        min((int(name == "S") + exact_cost(z)
             for name, z in moves(y, False)), default=inf)
        for _, y in moves(x, True)
    ), default=0)

def main():
    checked = 0
    for a, d in product(range(4, 41), repeat=2):
        for x in ((4, 4, a, d), (a, 4, 4, d), (a, d, 4, 4)):
            assert exact_cost(x) == 1, (x, exact_cost(x))
            checked += 1
    assert checked == 4107
    print(f"PASS: {checked} checks; memoized states={exact_cost.cache_info().currsize}")

if __name__ == "__main__":
    main()
