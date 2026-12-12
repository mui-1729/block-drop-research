"""Reproduce numeric+nimber cut transfer, arbitrary 4x4 layers, and independent external-move checks.
Run python verification/verify_two_phase_numeric_nimber_cuts.py 4
    python verification/verify_two_phase_numeric_nimber_cuts.py 5
"""
from functools import lru_cache
from itertools import product
from fractions import Fraction as Q
from collections import Counter
from random import Random
from math import ceil,floor
import sys
n=int(sys.argv[1]); K=8
assert n in (4,5)
INF=float('inf')
@lru_cache(None)
def simple(a,ai,b,bi):
    if a>b or (a==b and not(ai and bi)):return None
    if a==b:return a
    for p in range(100):
        d=1<<p
        lo=-INF if a==-INF else ceil(a*d) if ai else floor(a*d)+1
        hi=INF if b==INF else floor(b*d) if bi else ceil(b*d)-1
        if lo<=hi:return Q(max(lo,min(0,hi)),d)
    raise AssertionError((a,ai,b,bi))
@lru_cache(None)
def cut(a,ai,b,bi):
    x=simple(a,ai,b,bi)
    if x is not None:return (x,True,x,True)
    assert a!=-INF and b!=INF
    return a,ai,b,bi
def calc(L,R):
    lo=(-INF,False);hi=(INF,True);out=[]
    for k in range(K):
        a=max([lo]+[(c[k][2],c[k][3]) for c in L])
        b=min([hi]+[(c[k][0],not c[k][1]) for c in R])
        v=cut(a[0],not a[1],b[0],b[1]);out.append(v)
        lo=max(lo,(v[2],v[3]));hi=min(hi,(v[0],not v[1]))
    return tuple(out)
@lru_cache(None)
def cached(L,R):return calc(L,R)
def comp(c):return tuple((1<<v)-1 for v in c)
def canon(B):return min(B,B[::-1])
def top(B):return tuple(v.bit_length() for v in B)
@lru_cache(None)
def clear(B):
    d=[0]*n
    for i,v in enumerate(B):
        z=v&(v>>1)&(v>>2)&(v>>3);d[i]=z|(z<<1)|(z<<2)|(z<<3)
    for i in range(n-3):
        z=B[i]&B[i+1]&B[i+2]&B[i+3]
        for j in range(i,i+4):d[j]|=z
    if not any(d):return None
    return canon(comp(tuple((v&~z).bit_count() for v,z in zip(B,d))))
@lru_cache(None)
def edges(B,p,zero=False):
    t=top(B);out=[]
    for w in (1+p,2+p):
        for i in range(n-w+1):
            b=max(t[i:i+w]);h=4-w
            if b+h>n:continue
            E=canon(B[:i]+tuple(v|(((1<<h)-1)<<b) for v in B[i:i+w])+B[i+w:])
            if zero:out.append((canon(comp(top(E))),0,None));continue
            C=clear(E)
            if C is None:out.append((E,0,None));continue
            D=clear(C)
            out.append((C,1,None) if D is None else (D,2,C))
    return tuple(set(out))
@lru_cache(None)
def zval(B):
    return calc(*[[zval(E) for E,d,C in edges(B,p,True)] for p in range(2)])
S=[comp(c) for c in product(range(4),repeat=n) if c<=c[::-1] and clear(comp(c)) is None]
D=set(S);todo=list(S)
while todo:
    B=todo.pop()
    for p in range(2):
        for E,d,C in edges(B,p):
            if not d and E not in D:D.add(E);todo.append(E)
D=sorted(D,key=lambda B:(-sum(v.bit_count() for v in B),B))
Z=[comp(c) for c in product(range(n+1),repeat=n) if c<=c[::-1]]
assert (len(S),len(D),len(Z))==((91,231,325) if n==4 else (328,2029,3996))
def tail(v):return next((i for i in range(K-1) if all(x==v[i] for x in v[i:])),None)
def exact(vs):
    return {(a,k) for v in vs for k,(a,ai,b,bi) in enumerate(v) if a==b and ai and bi}
def layer(r,ls,boards):
    cur={}
    def get(E,d,C):
        if not d:return cur[E]
        if r<=d:return zval(canon(comp(top(C if d==2 and r==1 else E))))
        return ls[r-d][E]
    for B in boards:
        cur[B]=cached(*[frozenset(get(*x) for x in edges(B,p)) for p in range(2)])
    return cur
z=[zval(B) for B in Z]
ls=[{B:zval(canon(comp(top(B)))) for B in D}]
last=17 if n==4 else 9
for r in range(1,last+1):
    ls.append(layer(r,ls,D))
assert ls[-1]==ls[-2]==ls[-3]
allv=set(z)|{v for L in ls[1:] for v in L.values()}
assert len(allv)==(126 if n==4 else 276)
assert max(map(tail,allv))==3
assert len(exact(allv))==(17 if n==4 else 21)
assert len(set(ls[-1].values()))==(5 if n==4 else 8)
assert max(map(tail,ls[-1].values()))==1
assert max(r for r,L in enumerate(ls) if L!=ls[-1])==(14 if n==4 else 6)
assert max(r for r,L in enumerate(ls) if any(L[B]!=ls[-1][B] for B in S))==(14 if n==4 else 5)
print('D/Z total profiles',len(allv),'high',len(set(ls[-1].values())),'exact number+nim',sorted(exact(allv)),flush=True)
# All stable 4x4 input masks at every finite layer needed for the certificate.
if n==4:
    boards=sorted((B for B in product(range(16),repeat=4) if B<=B[::-1] and clear(B) is None),
                  key=lambda B:(-sum(v.bit_count() for v in B),B))
    assert len(boards)==20791
    seen=set(z);lastlayers=[]
    for r in range(1,18):
        cur=layer(r,ls,boards)
        assert all(cur[B]==ls[r][B] for B in D)
        seen.update(cur.values())
        if r>=15:lastlayers.append(cur)
        print('all4',r,'types',len(set(cur.values())),'tail counts',Counter(map(tail,cur.values())),flush=True)
    assert len(seen)==228 and max(map(tail,seen))==3 and len(exact(seen))==26
    assert lastlayers[1]==lastlayers[2]
    assert sum(lastlayers[0][B]!=lastlayers[1][B] for B in boards)==108
    assert len(set(lastlayers[2].values()))==24 and len(exact(lastlayers[2].values()))==10
    assert Counter(map(tail,lastlayers[2].values()))=={0:2150,1:18147,2:494}
    print('all4 353447 positive-budget states + 325 zero representatives; 228 types',flush=True)
else:
    # Arbitrary-mask sample only, not an all-input certificate for 5x5.
    @lru_cache(None)
    def proxy(B):
        def get(E,d,C):return ls[-1][E] if d else proxy(E)
        return cached(*[frozenset(get(*x) for x in edges(B,p)) for p in range(2)])
    assert all(proxy(B)==ls[-1][B] for B in D)
    rng=Random(1729);boards=set(D)
    while len(boards)<12029:
        B=canon(tuple(rng.randrange(32) for _ in range(5)))
        if clear(B) is None:boards.add(B)
    c=Counter(proxy(B) for B in boards)
    assert len(c)==20
    assert Counter({j:sum(cnt for v,cnt in c.items() if tail(v)==j) for j in range(3)})=={0:4079,1:7877,2:73}
    print('5x5 sample high types',len(c),'boards',len(boards),flush=True)
# Direct normal-play recurrence with actual nimber and number moves.
@lru_cache(None)
def direct(B,r,k,x,p):
    vals=[]
    for E,d,C in edges(B,p,r==0):
        v=C if d==2 and r==1 else E
        vals.append(direct(v,max(0,r-d),k,x,1-p))
    for j in range(k):vals.append(direct(B,r,j,x,1-p))
    if x.denominator==1:
        if (p==0 and x<0) or (p==1 and x>0):
            vals.append(direct(B,r,k,x+(1 if p==0 else -1),1-p))
    else:
        vals.append(direct(B,r,k,x+Q(1 if p==0 else -1,x.denominator),1-p))
    return (any if p==0 else all)(vals)
rng=Random(1729);count=0
for _ in range(150 if n==4 else 32):
    r=rng.randrange(4 if n==4 else 2);B=rng.choice(D);v=ls[r][B];k=rng.randrange(K if n==4 else 5)
    a,ai,b,bi=v[k]
    for x in {a,b,a-Q(1,16),a+Q(1,16),b-Q(1,16),b+Q(1,16),Q(0)}:
        assert direct(B,r,k,x,0)==(not(x>a or (x==a and ai)))
        assert direct(B,r,k,x,1)==(x<b or (x==b and bi))
        count+=2
    direct.cache_clear()
assert count==(1280 if n==4 else 254)
print('direct comparisons',count,'mismatch 0',flush=True)
