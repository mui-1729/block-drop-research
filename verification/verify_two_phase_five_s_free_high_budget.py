"""Reproduce the S-free nine-type tests (Python 3.10+).
No-full exhaustive input and seeded arbitrary masks with surrogate positive
infinitesimal exits, then selected actual r=8 Conway comparisons.
"""
from functools import lru_cache
from itertools import product
from collections import Counter
from fractions import Fraction
import random

n=5
def stable(b):
    return not any(x&(x>>1)&(x>>2)&(x>>3) for x in b) and not any(b[i]&b[i+1]&b[i+2]&b[i+3] for i in range(2))
def add(b,i,w,h):
    t=max(x.bit_length() for x in b[i:i+w])
    if t+h>5:return None
    y=list(b)
    for j in range(i,i+w):y[j]|=((1<<h)-1)<<t
    return tuple(y)
def fullclass(b):
    if not stable(b) or any(add(b,i,2,2) is not None for i in range(4)):return
    H=[i for i in range(3) if add(b,i,3,1) is not None]
    if not H:return
    J=tuple(i for i in range(5) if add(b,i,1,3) is not None)
    A=tuple(i for i in H if stable(add(b,i,3,1)))
    D=len(A)<len(H)
    cover=lambda j:any(all(i<=x<i+3 for x in j) for i in A)
    def loc(b,j):
        k=len(j);C=cover(j)
        moves=[(i,add(b,i,1,3)) for i in j]
        bad=any(not stable(y) for i,y in moves)
        safe=[(i,y) for i,y in moves if stable(y)]
        if C:
            if bad:return 'fuzzy'
            if k==2:
                i,y=safe[0];z=add(y,next(x for x in j if x!=i),1,3)
                if not stable(z):return 'neg'
            return Fraction(-1,2**k)
        if D:
            return 'pos' if bad or any(not cover(tuple(x for x in j if x!=i)) for i,y in safe) else Fraction(0)
        if k==2:return Fraction(1,2) if bad else Fraction(0)
        assert k==3
        i=j[1];y=add(b,i,1,3)
        if not stable(y):return Fraction(1,2)
        sub=loc(y,tuple(x for x in j if x!=i))
        return Fraction(3,4) if sub==Fraction(1,2) else Fraction(1,2)
    return loc(b,J)

G=[];ids={}
def game(l=(),r=()):
    k=tuple(sorted(set(l))),tuple(sorted(set(r)))
    if k not in ids:ids[k]=len(G);G.append(k)
    return ids[k]
z=game();star=game([z],[z]);up=game([z],[star])
@lru_cache(None)
def plus(a,b):
    return game([plus(x,b) for x in G[a][0]]+[plus(a,x) for x in G[b][0]],[plus(x,b) for x in G[a][1]]+[plus(a,x) for x in G[b][1]])
ups=[z,up,plus(up,up)];ups+=[plus(ups[-1],up)]
@lru_cache(None)
def ge(a,b):
    return not any(ge(b,x) for x in G[a][1]) and not any(ge(x,a) for x in G[b][0])
@lru_cache(None)
def num(a,d=1):
    if a==0:return z
    if d==1:return game([num(a-1)] if a>0 else [],[num(a+1)] if a<0 else [])
    if a%2==0:return num(a//2,d//2)
    return game([num(a-1,d)],[num(a+1,d)])
@lru_cache(None)
def geom(b):
    l=[];r=[]
    for w in (1,2,3):
        for i in range(6-w):
            y=add(b,i,w,4-w)
            if y is None:continue
            v=geom(y) if stable(y) else ups[2+((sum(y)+i)%2)]
            if w!=3:l.append(v)
            if w!=1:r.append(v)
    return game(l,r)

def check_g(g,pred):
    if isinstance(pred,Fraction):
        v=num(pred.numerator,pred.denominator);assert ge(g,v) and ge(v,g),(pred,g)
    else:
        if pred=='pos':assert ge(g,z) and not ge(z,g) and ge(g,star) and not ge(star,g),(pred,g)
        if pred=='neg':assert not ge(g,z) and ge(z,g) and not ge(g,star) and not ge(star,g),(pred,g)
        if pred=='fuzzy':assert not ge(g,z) and not ge(z,g) and ge(g,star) and not ge(star,g),(pred,g)
        for d in (1,2,4,8,16,256):
            for a in (-1,1):
                v=num(a,d)
                assert (ge(g,v),ge(v,g))==((True,False) if a<0 else (False,True)),(pred,g,a,d)
def event(b):
    ds=[0]*5
    for i,x in enumerate(b):
        for j in range(2):
            if x&(15<<j)==15<<j:ds[i]|=15<<j
    for i in range(2):
        z=b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4):ds[j]|=z
    if not any(ds):return None
    return tuple((1<<((a&~d).bit_count()))-1 for a,d in zip(b,ds))
@lru_cache(None)
def actual(b,r):
    l=[];rr=[]
    for w in (1,2,3):
        for i in range(6-w):
            y=add(b,i,w,4-w)
            if y is None:continue
            j=r
            while j and (c:=event(y)) is not None:y=c;j-=1
            v=actual(y,j)
            if w!=3:l.append(v)
            if w!=1:rr.append(v)
    return game(l,rr)
if __name__=='__main__':
    cnt=Counter();ex={};rng=random.Random(1729);samples={}
    for b in product(range(16),repeat=5):
        if any(max(x,y)<8 for x,y in zip(b,b[1:])):continue
        cl=fullclass(b)
        if cl is None:continue
        check_g(geom(b),cl)
        cnt[cl]+=1;ex.setdefault(cl,b)
        if cl not in samples:samples[cl]=[]
        if len(samples[cl])<12:samples[cl].append(b)
    print('all no-full',sum(cnt.values()),cnt,'examples',ex,flush=True)
    c2=Counter()
    for _ in range(100000):
        b=tuple(rng.randrange(32) for i in range(5));cl=fullclass(b)
        if cl is None:continue
        check_g(geom(b),cl);c2[cl]+=1
        if cl not in samples:samples[cl]=[]
        if len(samples[cl])<24 and b not in samples[cl]:samples[cl].append(b)
    print('random',sum(c2.values()),c2,flush=True)
    n=0
    for cl,bs in samples.items():
        for b in bs:
            check_g(actual(b,8),cl);n+=1
        print('actual',cl,len(bs),flush=True)
    print('actual total',n,'game nodes',len(G),'cache',actual.cache_info(),flush=True)
