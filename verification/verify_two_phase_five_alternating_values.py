"""Run the C++ companion with output alt5.tsv, then:
python verification/verify_two_phase_five_alternating_values.py alt5.tsv
Checks all 11991 structural exceptions at r=0..8, including arbitrary
integer / star / switch comparison via actual ordinary-play moves.
"""
from functools import lru_cache
from collections import Counter
from itertools import combinations
import sys
N=5
def comp(t):return tuple((1<<x)-1 for x in t)
def can(B):return min(B,B[::-1])
@lru_cache(None)
def clear(B):
    d=[0]*N
    for i,x in enumerate(B):
        a=x&(x>>1)&(x>>2)&(x>>3);d[i]=a|(a<<1)|(a<<2)|(a<<3)
    for i in range(N-3):
        a=B[i]&B[i+1]&B[i+2]&B[i+3]
        for j in range(i,i+4):d[j]|=a
    if not any(d):return None
    return comp([(x&~z).bit_count() for x,z in zip(B,d)])
@lru_cache(None)
def moves(B,p):
    t=[v.bit_length() for v in B];out=[]
    for w in (p+1,p+2):
        for i in range(N-w+1):
            a=max(t[i:i+w]);h=4-w
            if a+h<=N:out.append(can(B[:i]+tuple(v|(((1<<h)-1)<<a) for v in B[i:i+w])+B[i+w:]))
    return tuple(set(out))
def resolve(B,r):
    while r and (C:=clear(B)) is not None:B=C;r-=1
    if not r:B=comp([x.bit_length() for x in B])
    return can(B),r
@lru_cache(None)
def W(B,r,p,k):
    vals=[W(*resolve(E,r),1-p,k) for E in moves(B,p)]
    if (p==0 and k>0) or (p==1 and k<0):vals.append(W(B,r,1-p,k+(1 if p else -1)))
    return (any if p==0 else all)(vals)
@lru_cache(None)
def thresh(B,r,neg=False):
    for k in range(10):
        if (W(B,r,0,k) if neg else not W(B,r,1,-k)):return k
    raise ValueError
def signature(C):
    d=clear(C);assert d is not None
    e=clear(d)
    return can(d),None if e is None else can(e)
def T(sig,r,neg=False):
    d,e=sig
    if r==1 or e is None:return thresh(*resolve(d,0 if r==1 else r-1),neg)
    return thresh(*resolve(e,r-2),neg)
@lru_cache(None)
def direct(B,r,p,k,e,s):
    # Left win in G+k+e*+s{1|0}.
    vals=[direct(*resolve(C,r),1-p,k,e,s) for C in moves(B,p)]
    if e:vals.append(direct(B,r,1-p,k,0,s))
    if s:vals.append(direct(B,r,1-p,k+(1 if p==0 else 0),e,0))
    if (p==0 and k>0) or (p==1 and k<0):vals.append(direct(B,r,1-p,k+(1 if p else -1),e,s))
    return (any if p==0 else all)(vals)
seq=Counter();vex=set();vpart=set();hex=set();checks=0;ct=Counter()
for line in open(sys.argv[1] if len(sys.argv)>1 else 'alt5.tsv'):
    b,typ=line.split();b=int(b)
    B=can(tuple((b>>(5*i))&31 for i in range(5)))
    E=[i for i,x in enumerate(B) if x==0];ct[typ]+=1
    if typ=='V':
        assert not moves(B,1)
        for k in range(len(E)+1):
            for U in combinations(E,k):
                C=tuple(7 if i in U else x for i,x in enumerate(B))
                if clear(C) is not None:continue
                for v in set(E)-set(U):
                    D=C[:v]+(7,)+C[v+1:]
                    if clear(D) is not None:vpart.add(signature(D))
        d=signature(tuple(x or 7 for x in B));vex.add(d)
        v=[T(d,r) for r in range(1,9)]
        assert all(t in (0,1) for t in v) and v[4:]==[1]*4
        seq['V',len(E),tuple(v[:4])]+=1
        for r in range(9):
            k=len(E) if not r else len(E)-1+v[r-1]
            assert not direct(B,r,0,-k,0,0) and direct(B,r,1,-k,0,0),(B,r,k)
            checks+=2
    else:
        i=next(i for i in range(3) if all(x.bit_length()==3 for x in B[i:i+3]))
        d=signature(tuple(x|24 if i<=j<i+3 else x for j,x in enumerate(B)));hex.add(d)
        v=[T(d,r,True) for r in range(1,9)]
        assert all(t in (0,1) for t in v) and v[3:]==[0]*5
        seq['H',tuple(v[:3])]+=1
        for r in range(9):
            t=1 if not r else v[r-1];e=1-t;s=t
            assert not direct(B,r,0,0,e,s) and direct(B,r,1,0,e,s),(B,r,t)
            checks+=2
for d in vpart:
    for r in range(1,9):assert T(d,r) in (0,1)
assert ct=={'V':11235,'H':756}
assert checks==215838
assert (len(vpart),len(vex),len(hex))==(103,90,98)
print('exact comparisons',checks,'direct cache',direct.cache_info(),
      'V all/full exits',len(vpart),len(vex),'H exits',len(hex))
for k,v in sorted(seq.items()):print(k,v)
