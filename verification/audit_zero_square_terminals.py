"""Audit zero-square terminal claims of the eight old upper certificates."""
from functools import lru_cache
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
NAMES = (
    "width-five-h7-one-square",
    "seven-v2-h123-one-square",
    "seven-v2-s34-s45-two-square",
    "seven-v2-h35-two-square",
    "seven-v2-s56-two-square",
    "seven-v2-h57-two-square",
    "seven-v2-s67-two-square",
    "seven-v2-h456-two-square",
)

def moves(x, widths):
    for k in widths:
        for i in range(len(x)-k+1):
            v = min(x[i:i+k])-(4-k)
            if v >= 0:
                yield x[:i]+(v,)*k+x[i+k:]

@lru_cache(None)
def win(x, right):
    if right:
        return all(win(y, False) for y in moves(x, (2,3)))
    return any(win(y, True) for y in moves(x, (1,)))

def main():
    rows = failures = 0
    for name in NAMES:
        doc = (ROOT/"proofs"/(name+".md")).read_text(encoding="utf-8")
        items = [(m[1], tuple(map(int,m[2].split(",")))) for m in
                 re.finditer(r"^\|\s*(B\d+)\s*\|\s*\(([\d,\s]+)\)",doc,re.M)]
        bad = [(i,x) for i,x in items if not win(x, True)]
        print(name,len(items),bad)
        rows += len(items)
        failures += len(bad)
    print("rows:",rows,"failures:",failures,"local memo:",win.cache_info())
    assert rows == 486 and failures == 13
    assert not win((3,0,2,2,0,2,2), True)
    assert not win((7,0,2,2,2,2,2), True)

if __name__=="__main__":
    main()
