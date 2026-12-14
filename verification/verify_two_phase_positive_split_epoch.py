"""Independent minimax vs positive-budget split-epoch formula.
Run: python verification/verify_two_phase_positive_split_epoch.py
The boundary oracle is deliberately independent of the epoch formula.
"""
from itertools import product
from functools import lru_cache
from random import Random

def top(B):
    return tuple(v.bit_length() for v in B)

def moves(B,p):
    n=len(B);t=top(B)
    for k in ((1,2) if p==0 else (2,3)):
        for i in range(n-k+1):
            b=max(t[i:i+k]);h=4-k
            if b+h>n:continue
            mask=((1<<h)-1)<<b
            yield (k,i), B[:i]+tuple(v|mask for v in B[i:i+k])+B[i+k:]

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
    return tuple((1<<(v&~z).bit_count())-1 for v,z in zip(B,d))

def resolve(E,r):
    while r:
        C=clear(E)
        if C is None:break
        E=C;r-=1
    return E,r

@lru_cache(None)
def oracle(B,r,p):
    return (any if p==0 else all)(oracle(*resolve(E,r),1-p) for _,E in moves(B,p))

def split(B):
    n=len(B);t=top(B)
    return all(max(t[i:i+3])==n for i in range(n-2))

def evaluate(B,r,p):
    assert r and clear(B) is None and split(B)
    @lru_cache(None)
    def local(U):
        E=list(B)
        for a in U:
            for j,v in enumerate(foot[a]): E[j]|=v
        return tuple(E)
    foot={a:tuple(v^w for v,w in zip(E,B)) for a,E in list(moves(B,0))+list(moves(B,1))}
    def cols(a):
        k,i=a
        return set(range(i,i+k))
    def j(U):
        taken=set().union(*(cols(a) for a in U))
        return sum(a[0]==2 and not cols(a)&taken for a in foot)
    @lru_cache(None)
    def opts(U,p):
        E=local(U);exitvals=[];safe=[]
        for a,F in moves(E,p):
            if clear(F) is not None:exitvals.append(oracle(*resolve(F,r),1-p))
            else:
                assert a in foot and all(not cols(a)&cols(b) for b in U),(B,U,a)
                W=tuple(sorted(U+(a,)))
                assert F==local(W)
                if p==1:assert j(W)<j(U)
                safe.append(W)
        return (any(exitvals) if p==0 else all(exitvals)),safe
    def base(U):return opts(U,1)[0]
    @lru_cache(None)
    def q(U,k):
        if k==0:return base(U)
        v,ns=opts(U,1)
        for W in ns:
            a,ls=opts(W,0)
            v=v and (a or any(q(F,k-1) for F in ls))
        return v
    if p==1:return q((),j(()))
    a,ls=opts((),0)
    return a or any(q(U,j(U)) for U in ls)

if __name__=='__main__':
    rng=Random(1729)
    b4=[B for B in product(range(16),repeat=4) if split(B) and clear(B) is None]
    b5=set()
    while len(b5)<2000:
        B=tuple(rng.randrange(32) for _ in range(5))
        if split(B) and clear(B) is None:b5.add(B)
    print('stable split boards',len(b4),len(b5),flush=True)
    for n,boards,rs in [(4,b4,(1,2,3)),(5,b5,(1,2,3))]:
        count=0
        for B in boards:
            for r in rs:
                for p in (0,1):
                    assert evaluate(B,r,p)==oracle(B,r,p),(B,r,p)
                    count+=1
        print(n,'comparisons',count,'mismatch 0; oracle cache',oracle.cache_info(),flush=True)
        oracle.cache_clear();clear.cache_clear()
