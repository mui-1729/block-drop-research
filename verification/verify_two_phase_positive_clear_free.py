"""Verify clear-free criterion, exact value and compact-origin reachability.
Run: python verification/verify_two_phase_positive_clear_free.py
"""
from verify_two_phase_positive_split_epoch import top,moves,clear,resolve,split
from itertools import product
from functools import lru_cache
from random import Random
from collections import deque

def spec(B):
    n=len(B);t=top(B)
    if any(t[i]>0 for i in range(n) if t[i]<=n-3):return None
    legalS=[i for i in range(n-1) if max(t[i:i+2])<=n-2]
    for i in legalS:
        m=max(t[i:i+2])
        if n==4 and m!=2:return None
        if n==5 and t[i:i+2]!=(3,3):return None
        mask=3<<m
        if any((v|mask)&((v|mask)>>1)&((v|mask)>>2)&((v|mask)>>3) for v in B[i:i+2]):return None
    U=list(B)
    for p in (0,1):
        for a,E in moves(B,p):
            for i,v in enumerate(E):U[i]|=v
    if any(U[i]&U[i+1]&U[i+2]&U[i+3] for i in range(n-3)):return None
    k=sum(t[i]<=n-3 and not any(i in (j,j+1) for j in legalS) for i in range(n))
    return k,len(legalS)%2

@lru_cache(None)
def any_event(B):
    for p in (0,1):
        for a,E in moves(B,p):
            if clear(E) is not None or any_event(E):return True
    return False

@lru_cache(None)
def diff(B,r,k,e,p):
    # B + (-k) + e*; all comparison components independent
    vals=[diff(*resolve(E,r),k,e,1-p) for _,E in moves(B,p)]
    if p==1 and k:vals.append(diff(B,r,k-1,e,0))
    if e:vals.append(diff(B,r,k,0,1-p))
    return (any if p==0 else all)(vals)

def compact_closure(n):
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
    split_states=[(B,p) for B,p in seen if split(B)]
    nonzero=[(B,p) for B,p in split_states if spec(B) not in (None,(0,0))]
    print(n,'compact-origin closure',len(seen),'split',len(split_states),'clear-free nonzero',len(nonzero))
    assert not nonzero

if __name__=='__main__':
    rng=Random(1729)
    b4=[B for B in product(range(16),repeat=4) if split(B) and clear(B) is None]
    b5=set()
    while len(b5)<5000:
        B=tuple(rng.randrange(32) for _ in range(5))
        if split(B) and clear(B) is None:b5.add(B)
    for n,boards in ((4,b4),(5,b5)):
        count=0;types={}
        for B in boards:
            s=spec(B)
            assert (s is None)==any_event(B),(B,s,any_event(B))
            if s is not None:
                k,e=s;types[s]=types.get(s,0)+1
                for r in (0,1,2):
                    assert not diff(B,r,k,e,0) and diff(B,r,k,e,1),(B,r,s)
                    count+=2
        print(n,'event criterion',len(boards),'exact-value comparisons',count,'types',types,'mismatch 0',flush=True)
        any_event.cache_clear();diff.cache_clear();clear.cache_clear()
        compact_closure(n)
    for B in ((0,2,8,0),(4,4,16,0,16)):
        assert spec(B)==(1,1)
        print('example',B,spec(B))
