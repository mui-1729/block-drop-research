"""Finite sanity check for F_R(4,4,c,d)=1, c,d>=4.

The theorem is proved analytically in proofs/width-four-minimum-four-left-pair.md.
This script only checks the finite rectangle 4<=c,d<=40.
"""
from functools import lru_cache
from itertools import product
from math import inf

def moves(x, right):
    specs = (("S", 2), ("H", 3)) if right else (("V", 1), ("S", 2))
    for name, width in specs:
        for i in range(len(x) - width + 1):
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
    for c, d in product(range(4, 41), repeat=2):
        got = exact_cost((4, 4, c, d))
        assert got == 1, ((4, 4, c, d), got)
        checked += 1
    assert checked == 1369
    print(f"PASS: {checked} states; all have exact cost 1.")
    print(f"memoized states: {exact_cost.cache_info().currsize}")

if __name__ == "__main__":
    main()
