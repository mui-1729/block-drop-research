"""Check local high-residual formulas against independent first-event oracle."""
from functools import lru_cache
from itertools import product
from random import Random

def clearable(B):
    return any(v&(v>>1)&(v>>2)&(v>>3) for v in B) or any(B[i]&B[i+1]&B[i+2]&B[i+3] for i in range(len(B)-3))
def moves(B,p):
    n=len(B);top=tuple(v.bit_length() for v in B)
    for k in ((1,2) if p==0 else (2,3)):
        for i in range(n-k+1):
            b=max(top[i:i+k]);t=b+4-k
            if t>n:continue
            mask=((1<<(4-k))-1)<<b
            E=B[:i]+tuple(v|mask for v in B[i:i+k])+B[i+k:]
            yield E,k,i,t
@lru_cache(None)
def oracle(B,p):
    n=len(B)
    return (any if p==0 else all)((n==5) if clearable(E) else oracle(E,1-p) for E,*_ in moves(B,p))
def four_R_split(B):
    assert any(v.bit_length()==4 for v in B)
    R=list(moves(B,1))
    if not R:return True
    if any(k==3 for E,k,i,t in R):return False
    assert len(R)==1
    E,k,i,t=R[0]
    if clearable(E) or t==2:return False
    return any(k==1 and not clearable(F) for F,k,j,s in moves(E,0))
def four_L(B):
    if any(v.bit_length()==4 for v in B):
        return any(not clearable(E) and four_R_split(E) for E,*_ in moves(B,0))
    return any(k==2 and t==4 and not clearable(E) and not any(moves(E,1)) for E,k,i,t in moves(B,0))
def four(B,p):
    if p==0:return four_L(B)
    if any(v.bit_length()==4 for v in B):return four_R_split(B)
    return all(not clearable(E) and four_L(E) for E,*_ in moves(B,1))
def rank(B):
    return sum(v.bit_length()<=3 for v in B)//2+(5-sum(v.bit_length()==5 for v in B))//3
def highR(B):
    return (E for E,k,i,t in moves(B,1) if t>=4 and not clearable(E))
def five_R(B,j):
    if j==0:return True
    def reply(E):
        return any(clearable(F) or five_R(F,j-1) for F,*_ in moves(E,0))
    return all(reply(E) for E in highR(B))
def five(B,p):
    if p==1:return five_R(B,rank(B))
    return any(clearable(E) or five_R(E,rank(E)) for E,*_ in moves(B,0))
if __name__=='__main__':
    count=0
    for B in product(range(16),repeat=4):
        if clearable(B):continue
        for p in (0,1):
            assert four(B,p)==oracle(B,p),(B,p)
            count+=1
    print('four all stable masks',count,'mismatches 0')
    oracle.cache_clear()
    seen=set();todo=[tuple((1<<v)-1 for v in c) for c in product(range(4),repeat=5)]
    while todo:
        B=todo.pop()
        if B in seen or clearable(B):continue
        seen.add(B)
        for p in (0,1):
            todo.extend(E for E,*_ in moves(B,p) if not clearable(E))
    print('five compact descendant boards (both-turn expanded)',len(seen))
    rng=Random(1729);sample=set()
    while len(sample)<10000:
        B=tuple(rng.randrange(32) for _ in range(5))
        if not clearable(B):sample.add(B)
    for B in seen|sample:
        for p in (0,1):
            assert five(B,p)==oracle(B,p),(B,p)
        for E in highR(B):assert rank(E)<rank(B)
    print('five total both-turn comparisons',2*len(seen|sample),'mismatches 0')
