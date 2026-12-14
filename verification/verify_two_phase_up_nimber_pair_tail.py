"""Verify all-nimber pair calculus, finite tails and symbolic transfer.
Run: python verification/verify_two_phase_up_nimber_pair_tail.py 4
     python verification/verify_two_phase_up_nimber_pair_tail.py 5
The imported verifier also runs the preceding four-threshold certificate.
"""
from verify_two_phase_up_threshold_affine import (
    n, f, u, INF, compact, canon, edges, solve, S, D, Aff, base, p, q, R
)
from functools import lru_cache
from itertools import product
from collections import Counter

J=4

def calc(B,get,zero=False,aff=False):
    a,b=(Aff(-1),Aff(INF)) if aff else (-1,INF)
    out=[]
    for j in range(J):
        A=[max((get(E,d,C)[j][2+e] for E,d,C in edges(B,f,zero)),default=a)
           for e in (0,1)]
        Q=[min((get(E,d,C)[j][e] for E,d,C in edges(B,u,zero)),default=b)
           for e in (0,1)]
        v=solve(*(max(x,a) for x in A),*(min(x,b) for x in Q))
        if aff:v=tuple(x if isinstance(x,Aff) else Aff(x) for x in v)
        out.append(v)
        a=max(a,*v[2:])
        b=min(b,*v[:2])
    return tuple(out)

@lru_cache(None)
def zero(B):
    B=canon(compact(tuple(v.bit_length() for v in B)))
    return calc(B,lambda E,d,C:zero(E),True)

@lru_cache(None)
def direct(B,r,turn,m,k):
    opts=[direct(C if d==2 and r==1 else E,max(0,r-d),1-turn,m,k)
          for E,d,C in edges(B,turn,r==0)]
    if m:opts.append(direct(B,r,1-turn,m-1,k^int(turn==f)))
    opts.extend(direct(B,r,1-turn,m,l) for l in range(k))
    return (any if turn==f else all)(opts)

def tail(v):
    return next((j for j in range(J-1)
                 if all(t==v[j] for t in v[j:])
                 and v[j][0]==v[j][1] and v[j][2]==v[j][3]),None)

def expected(r):
    if n==4:return -1 if r<15 else r-12
    return -1 if r<6 else r-5-(r-4)//6

def check(L,r,sym=False):
    assert all(tail(v) is not None for v in L.values())
    if r>=(8 if n==4 else 7):assert all(tail(v)<=1 for v in L.values())
    vals=[x for B in S for t in L[B] for x in t]
    assert min(vals)==(Aff(expected(r),q) if sym else expected(r))
    if r>=(15 if n==4 else 6):
        assert all(t[e]>=t[e+2] for B in S for t in L[B] for e in (0,1))

cs0=[compact(c) for c in product(range(n+1),repeat=n) if c<=c[::-1]]
assert len(cs0)==(325 if n==4 else 3996)
assert all(tail(zero(B))<=1 for B in cs0)
print('zero tails',Counter(tail(zero(B)) for B in cs0),flush=True)
layers=[{B:zero(B) for B in D}]
for r in range(1,R+1):
    cur={}
    def get(E,d,C):
        if not d:return cur[E]
        if r<=d:return zero(C if d==2 and r==1 else E)
        return layers[r-d][E]
    for B in D:cur[B]=calc(B,get)
    layers.append(cur)
for r,L in enumerate(layers):check(L,r)
print('finite layers',len(layers),'D',len(D),flush=True)

count=0
for r in range(5):
    for B in S:
        for turn,m,k in product(range(2),range(5),range(6)):
            j,e=divmod(k,2)
            assert (m<=layers[r][B][j][(0 if turn==f else 2)+e])==direct(B,r,turn,m,k),(B,r,turn,m,k)
            count+=1
assert count==(27300 if n==4 else 98400)
if n==4:
    B=compact((0,2,0,3))
    assert not direct(B,2,f,0,2) and direct(B,2,u,0,2)
    print('exact low-budget example G=*2 verified')
print('direct comparisons',count,'mismatch 0',flush=True)
direct.cache_clear()

T={i:{B:tuple(tuple(Aff(x,0 if x==INF else y-x)
                      for x,y in zip(a,b))
                for a,b in zip(layers[base+i][B],layers[base+i+p][B]))
      for B in D} for i in range(-2,p)}
for i in range(p):
    cur={}
    def get(E,d,C):return (T[i-d] if d else cur)[E]
    for B in D:cur[B]=calc(B,get,aff=True)
    assert cur==T[i],i
    check(T[i],base+i,True)
for i in (-2,-1):
    assert {B:tuple(tuple(Aff(x.a+x.b,x.b) for x in t) for t in v)
            for B,v in T[i].items()}==T[i+p]
print('symbolic coordinates',len(D)*16*p,'all-nim minimums and non-cancellation verified',flush=True)
