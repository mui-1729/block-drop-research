"""Reproduce the independent checks of the four-square safety invariant.
Run: python verification/verify_two_phase_four_safety_integer.py
"""
from functools import lru_cache
from itertools import product
from collections import Counter

def compact(c):return tuple((1<<v)-1 for v in c)
def tops(B):return tuple(v.bit_length() for v in B)
def good(c):return 3 in c or 2 not in c

def moves(B,p):
    n=len(B);t=tops(B)
    for k in ((1,2) if p==0 else (2,3)):
        for i in range(n-k+1):
            b=max(t[i:i+k]);l=4-k
            if b+l<=n:
                yield (k,i,b),B[:i]+tuple(v|(((1<<l)-1)<<b) for v in B[i:i+k])+B[i+k:]

@lru_cache(None)
def clear(B):
    n=len(B);d=[0]*n
    for i,v in enumerate(B):
        a=v&(v>>1)&(v>>2)&(v>>3)
        d[i]=a|(a<<1)|(a<<2)|(a<<3)
    for i in range(n-3):
        a=B[i]&B[i+1]&B[i+2]&B[i+3]
        for j in range(i,i+4):d[j]|=a
    if not any(d):return None
    return compact(tuple((v&~z).bit_count() for v,z in zip(B,d)))

def resolve(E,r):
    while r:
        C=clear(E)
        if C is None:break
        E=C;r-=1
    return E,r

@lru_cache(None)
def clock(B,r,p,k):
    vals=[clock(*resolve(E,r),1-p,k) for _,E in moves(B,p)]
    if (p==0 and k>0) or (p==1 and k<0):
        vals.append(clock(B,r,1-p,k-(1 if k>0 else -1)))
    return (any if p==0 else all)(vals)

@lru_cache(None)
def only(B,p):
    return max([0]+[1+only(E,p) for _,E in moves(B,p) if clear(E) is None])

def pick(B,p,k,i):
    return next(E for (a,j,_),E in moves(B,p) if (a,j)==(k,i))

def choose_left(c):
    z=[i for i,h in enumerate(c) if h==0]
    if len(z)>=2 or min(h for h in c if h)>1:return 1,z[0]
    if good(c):return 1,c.index(1)
    return 2,next(i for i in range(3) if min(c[i:i+2])>=1)

def reply(c,a):
    k,i,b=a
    outside=[j for j in range(4) if not i<=j<i+k]
    if k==3:
        j=outside[0]
        if b==0:return 2,i
        assert b==1
        if c[j]==1 or all(c[t]==1 for t in range(i,i+3)):return 1,j
        assert c[j]==0
        return 2,next(t for t in range(i,i+2) if c[t]!=c[t+1])
    if b==0:return 2,i
    assert b==1
    return 1,next((j for j in outside if c[j]==1),next((j for j in outside if c[j]==0),None))

if __name__=='__main__':
    cs=[c for c in product(range(4),repeat=4) if clear(compact(c)) is None]
    assert len(cs)==175 and sum(map(good,cs))==125
    d=Counter()
    for c in cs:
        B=compact(c)
        E=pick(B,0,*choose_left(c));C,r=resolve(E,2)
        assert C==compact(tops(C)) and good(tops(C))
        d['L clear' if r<2 else 'L safe']+=1
        if not good(c):continue
        for a,E in moves(B,1):
            if clear(E) is not None:continue
            F=pick(E,0,*reply(c,a));D,r=resolve(F,2)
            if r<2:assert good(tops(D))
            else:assert all(clear(Y) is not None for _,Y in moves(F,1))
            d['reply clear' if r<2 else 'reply safe']+=1
    print('prescribed strategies',d)
    assert d=={'L clear':104,'L safe':71,'reply clear':95,'reply safe':11}
    print('bad compact right-only length',Counter(only(compact(c),1) for c in cs if not good(c)))
    count=0
    for B in product(range(16),repeat=4):
        if clear(B) is not None:continue
        assert only(B,0)<=3 and only(B,1)<=3
        count+=1
    assert count==41503
    print('stable masks with one-side length <=3',count)
    count=0
    for x in product(range(5),repeat=4):
        B=compact(tuple(4-v for v in x))
        for p in (0,1):
            assert clock(B,0,p,2) and not clock(B,0,p,-3)
            count+=2
    print('zero-clock comparisons',count)
    count=0
    for c in cs:
        for r in range(1,18):
            for p in (0,1):
                assert clock(compact(c),r,p,4) and not clock(compact(c),r,p,-3)
                count+=2
    print('compact bound comparisons',count)
    previous=None;diffs=[]
    layers=[]
    for r in range(18):
        U=tuple(clock(compact(c),r,p,k) for c in cs for p in (0,1) for k in range(-2,5))
        if previous is not None:diffs.append(sum(a!=b for a,b in zip(U,previous)))
        previous=U;layers.append(U)
    assert layers[15]==layers[16]==layers[17]
    print('layer diffs',diffs)
    assert diffs==[296,130,79,53,74,74,78,71,69,60,56,49,45,16,4,0,0]
    d=Counter()
    for c in cs:
        t=tuple(next(k for k in range(-2,5) if clock(compact(c),15,p,k)) for p in (0,1))
        assert t==(1,1 if good(c) else 2)
        d[(good(c),t)]+=1
    print('fixed point threshold types',d)
    assert clock(compact((0,2,0,2)),2,0,2) and not clock(compact((0,2,0,2)),2,1,2)
    print('counterexample confirmed')
