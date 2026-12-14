"""Canonicalization-free numeric cuts, checked against ordinary Conway order.
Run: python verification/verify_two_phase_square_numeric_cuts.py 4
     python verification/verify_two_phase_square_numeric_cuts.py 5
"""
from functools import lru_cache
from itertools import product
import sys
n=int(sys.argv[1]);nodes=[];intern={}
def mk(L,R):
    key=tuple(sorted(set(L))),tuple(sorted(set(R)))
    if key not in intern:intern[key]=len(nodes);nodes.append(key)
    return intern[key]
zero=mk([],[])
@lru_cache(None)
def nim(k):return mk([nim(j) for j in range(k)],[nim(j) for j in range(k)])
@lru_cache(None)
def le(a,b):
    if a==b:return True
    return not any(le(b,c) for c in nodes[a][0]) and not any(le(c,a) for c in nodes[b][1])
def canon(B):return min(B,B[::-1])
def tops(B):return tuple(v.bit_length() for v in B)
def comp(c):return tuple((1<<v)-1 for v in c)
@lru_cache(None)
def clear(B):
    d=[0]*n
    for i,v in enumerate(B):
        z=v&(v>>1)&(v>>2)&(v>>3);d[i]=z|(z<<1)|(z<<2)|(z<<3)
    for i in range(n-3):
        z=B[i]&B[i+1]&B[i+2]&B[i+3]
        for j in range(i,i+4):d[j]|=z
    if not any(d):return None
    return comp(tuple((v&~z).bit_count() for v,z in zip(B,d)))
@lru_cache(None)
def game(B,r):
    t=tops(B);out=[]
    for p in range(2):
        ch=[]
        for w in ((1,2) if p==0 else (2,3)):
            for i in range(n-w+1):
                b=max(t[i:i+w]);h=4-w
                if b+h>n:continue
                E=B[:i]+tuple(v|(((1<<h)-1)<<b) for v in B[i:i+w])+B[i+w:];j=r
                while j:
                    C=clear(E)
                    if C is None:break
                    E=C;j-=1
                if not j:E=comp(tops(E))
                ch.append(game(canon(E),j))
        out.append(ch)
    return mk(*out)

from fractions import Fraction as F
from collections import Counter
from math import ceil,floor

def simple(a,ai,b,bi):
    if a is not None and b is not None and (a>b or (a==b and not(ai and bi))):return None
    if a is not None and b is not None and a==b:return a
    for p in range(100):
        d=1<<p
        lo=None if a is None else (ceil(a*d) if ai else floor(a*d)+1)
        hi=None if b is None else (floor(b*d) if bi else ceil(b*d)-1)
        if lo is not None and hi is not None and lo>hi:continue
        z=0
        if lo is not None and z<lo:z=lo
        if hi is not None and z>hi:z=hi
        return F(z,d)
    raise AssertionError((a,ai,b,bi))
@lru_cache(None)
def cuts(x):
    L,R=nodes[x]
    ls=[cuts(y) for y in L];rs=[cuts(y) for y in R]
    a=max((z[2] for z in ls),default=None)
    b=min((z[0] for z in rs),default=None)
    ai=all(not z[3] for z in ls if z[2]==a)
    bi=all(not z[1] for z in rs if z[0]==b)
    q=simple(a,ai,b,bi)
    if q is not None:return q,True,q,True
    assert a is not None and b is not None
    return a,ai,b,bi

def num(c):return c[0] if c[0]==c[2] and c[1] and c[3] else None

S=[comp(c) for c in product(range(4),repeat=n) if c<=c[::-1] and clear(comp(c)) is None]
@lru_cache(None)
def moves(B):
    t=tops(B);out=[]
    for p in range(2):
        ch=[]
        for w in ((1,2) if p==0 else (2,3)):
            for i in range(n-w+1):
                b=max(t[i:i+w]);h=4-w
                if b+h<=n:ch.append(canon(B[:i]+tuple(v|(((1<<h)-1)<<b) for v in B[i:i+w])+B[i+w:]))
        out.append(tuple(set(ch)))
    return tuple(out)
D=set(S);todo=list(S)
while todo:
    B=todo.pop()
    for E in moves(B)[0]+moves(B)[1]:
        if clear(E) is None and E not in D:D.add(E);todo.append(E)
star=nim(1);up=mk([zero],[star]);down=mk([star],[zero]);minus1=mk([],[zero]);bad=mk([down],[minus1])
@lru_cache(None)
def proxy(B):
    out=[]
    for ch in moves(B):
        c=[]
        for E in ch:
            C=clear(E)
            if C is None:c.append(proxy(E));continue
            while (K:=clear(C)) is not None:C=K
            t=tops(C)
            c.append(up if n==5 else down if 3 in t or 2 not in t else bad)
        out.append(c)
    return mk(*out)

cutoff=17 if n==4 else 8
low=[game(comp(c),0) for c in product(range(n+1),repeat=n) if c<=c[::-1]]
for r in range(1,cutoff):low.extend(game(B,r) for B in D)
high=[proxy(B) for B in D]
assert len(low)==(4021 if n==4 else 18199) and len(high)==(231 if n==4 else 2029)
assert set(map(cuts,high))<=set(map(cuts,low))
for tag,roots in [('low',low),('high',high)]:
    profiles=Counter(cuts(x) for x in roots)
    values=Counter()
    for c,count in profiles.items():
        if (q:=num(c)) is not None:values[q]+=count
    assert len(profiles)==({4:64,5:105}[n] if tag=='low' else {4:5,5:8}[n])
    assert sum(values.values())==({4:1585,5:4657}[n] if tag=='low' else {4:80,5:400}[n])
    endpoints=sorted(set(c[i] for c in profiles for i in (0,2)))
    print(n,tag,'inputs',len(roots),'profiles',len(profiles),'numbers',sum(values.values()),'alphabet',[(str(q),values[q]) for q in sorted(values)],'endpoints',[str(q) for q in endpoints],flush=True)
    if tag=='high':
        print('profiles high',[(str(a),ai,str(b),bi,cnt) for (a,ai,b,bi),cnt in sorted(profiles.items())],flush=True)
print('last D layer differing from high proxy',max((r for r in range(1,cutoff) if any(cuts(game(B,r))!=cuts(proxy(B)) for B in D)),default=0),flush=True)

@lru_cache(None)
def number(q):
    if q==0:return zero
    if q.denominator==1:
        return mk([number(q-1)],[]) if q>0 else mk([],[number(q+1)])
    e=F(1,q.denominator)
    return mk([number(q-e)],[number(q+e)])
from random import Random
rng=Random(1729);sample=rng.sample(low,100)+rng.sample(high,100)
checks=0
for x in sample:
    a,ai,b,bi=cuts(x)
    tests={a,b,a-F(1,32),a+F(1,32),b-F(1,32),b+F(1,32),F(0)}
    for q in tests:
        y=number(q)
        assert le(x,y)==(q>a or (q==a and ai)),(n,x,q,cuts(x),'upper')
        assert le(y,x)==(q<b or (q==b and bi)),(n,x,q,cuts(x),'lower')
        checks+=2
print('independent ordinary Conway order comparisons',checks,flush=True)
