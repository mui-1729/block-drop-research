"""Verify geometric epoch bounds and their boundary formula against minimax.
Run: python verification/verify_two_phase_short_epoch_rank.py
"""
from verify_two_phase_positive_split_epoch import top,moves,clear,resolve,oracle
from collections import deque,Counter
from random import Random
from itertools import product
from functools import lru_cache

def closure(n):
    todo=deque();seen=set()
    for c in product(range(4),repeat=n):
        B=tuple((1<<v)-1 for v in c)
        if clear(B) is None:
            for p in (0,1):todo.append((B,p))
    while todo:
        B,p=s=todo.popleft()
        if s in seen:continue
        seen.add(s)
        for a,E in moves(B,p):
            if clear(E) is None:todo.append((E,1-p))
    return seen

@lru_cache(None)
def length(B,p):
    return max([0]+[1+length(E,1-p) for a,E in moves(B,p) if clear(E) is None])

@lru_cache(None)
def relaxed4(B):
    children=[]
    for k in (1,2,3):
        for i in range(5-k):
            b=max(top(B)[i:i+k]);h=4-k
            if b+h>5:continue
            E=B[:i]+tuple(v|(((1<<h)-1)<<b) for v in B[i:i+k])+B[i+k:]
            if any(v&(v>>1)&(v>>2)&(v>>3) for v in E):continue
            children.append(E)
    return max([0]+[1+relaxed4(E) for E in children])

def eval_rank(B,r,p,j):
    @lru_cache(None)
    def opts(E,p):
        good=[];safe=[]
        for a,F in moves(E,p):
            if clear(F) is None:safe.append(F)
            else:good.append(oracle(*resolve(F,r),1-p))
        return (any(good) if p==0 else all(good)),safe
    @lru_cache(None)
    def Q(E,k):
        a,rs=opts(E,1)
        if not k:return a
        return a and all((lambda z:z[0] or any(Q(F,k-1) for F in z[1]))(opts(W,0)) for W in rs)
    if p==1:return Q(B,j)
    a,ls=opts(B,0)
    return a or any(Q(W,j) for W in ls)

if __name__=='__main__':
    c4=closure(4);c5=closure(5)
    for n,C in ((4,c4),(5,c5)):
        d=Counter(length(B,p) for B,p in C)
        print(n,'compact-origin states',len(C),'nonclear length distribution',dict(sorted(d.items())))
    assert all(length(B,p)<=2 for B,p in c4)
    roots=[(0,)*4]+[tuple(1<<y if j==i else 0 for j in range(4)) for i in range(4) for y in range(5)]
    assert len(roots)==21 and all(relaxed4(B)<=4 for B in roots)
    print('relaxed width-four height-five initial <=1 cell',len(roots),'max',max(map(relaxed4,roots)))
    rng=Random(1729);b5=set()
    while len(b5)<5000:
        B=tuple(rng.randrange(32) for _ in range(5))
        if 5 in top(B) and clear(B) is None:b5.add(B)
    for n,states,j in ((4,c4,1),(5,[(B,p) for B in b5 for p in (0,1)],2)):
        count=0
        for B,p in states:
            if n==5:assert length(B,p)<=4
            for r in (1,2,3):
                assert eval_rank(B,r,p,j)==oracle(B,r,p),(B,r,p,j)
                count+=1
        print(n,'rank formula comparisons',count,'mismatch 0')
        oracle.cache_clear();clear.cache_clear()
