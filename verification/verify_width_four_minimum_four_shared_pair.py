"""Finite sanity check for the width-four central (4,4) theorem.

The proof is in proofs/width-four-minimum-four-shared-pair.md and uses
only direct replies plus the pooled width-two modulo-five lemma.
This script is a finite check, not the proof.
"""
from functools import lru_cache
from math import inf

def moves(x, right):
    for width in ((2,3) if right else (1,2)):
        for i in range(len(x)-width+1):
            h=min(x[i:i+width])-(4-width)
            if h>=0:
                yield width, x[:i]+(h,)*width+x[i+width:]

@lru_cache(None)
def value(x):
    return max((
        min((int(width==2)+value(z) for width,z in moves(y,False)), default=inf)
        for _,y in moves(x,True)
    ), default=0)

def main():
    checked=0
    for a in range(4,41):
        for d in range(4,41):
            assert value((a,4,4,d))<=1,(a,d,value((a,4,4,d)))
            checked+=1
    print("PASS:",checked,"central-(4,4) states")

if __name__=="__main__":
    main()
