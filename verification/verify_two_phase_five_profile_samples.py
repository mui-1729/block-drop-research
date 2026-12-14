"""Direct external-move verification of C++ sample records.
Run the all-stable C++ verifier to produce cut_samples.tsv, then
python verification/verify_two_phase_five_profile_samples.py cut_samples.tsv
The default scope is the executed r=1,2 sample, including exact *3.
The larger all-budget direct-fraction run did not finish within the limit.
"""
from fractions import Fraction as F
from functools import lru_cache
import sys
def comp(t):return tuple((1<<x)-1 for x in t)
def can(B):return min(B,B[::-1])
@lru_cache(None)
def clear(B):
    d=[0]*5
    for i,x in enumerate(B):
        a=x&(x>>1)&(x>>2)&(x>>3);d[i]=a|(a<<1)|(a<<2)|(a<<3)
    for i in range(2):
        a=B[i]&B[i+1]&B[i+2]&B[i+3]
        for j in range(i,i+4):d[j]|=a
    if not any(d):return None
    return comp([(x&~z).bit_count() for x,z in zip(B,d)])
@lru_cache(None)
def moves(B,p):
    t=[v.bit_length() for v in B];out=[]
    for w in (p+1,p+2):
        for i in range(6-w):
            a=max(t[i:i+w]);h=4-w
            if a+h<=5:out.append(can(B[:i]+tuple(v|(((1<<h)-1)<<a) for v in B[i:i+w])+B[i+w:]))
    return tuple(set(out))
def resolve(B,r):
    while r and (C:=clear(B)) is not None:B=C;r-=1
    if not r:B=comp([x.bit_length() for x in B])
    return can(B),r
@lru_cache(None)
def direct(B,r,p,k,q):
    # Left win in G+*k-q; do not use the numeric-cut arithmetic.
    vals=[direct(*resolve(E,r),1-p,k,q) for E in moves(B,p)]
    vals.extend(direct(B,r,1-p,j,q) for j in range(k))
    if q.denominator==1:
        if (p==0 and q<0) or (p==1 and q>0):vals.append(direct(B,r,1-p,k,q+(1 if p==0 else -1)))
    else:vals.append(direct(B,r,1-p,k,q+F(1 if p==0 else -1,q.denominator)))
    return (any if p==0 else all)(vals)
checks=0;witnesses=[]
for l in open(sys.argv[1] if len(sys.argv)>1 else 'cut_samples.tsv'):
    x,r,k,a,ai,b,bi=map(int,l.split())
    if r>2:continue
    B=can(tuple((x>>(5*i))&31 for i in range(5)));a,b=F(a,65536),F(b,65536)
    for q in {a,b,a-F(1,32),a+F(1,32),b-F(1,32),b+F(1,32),F(0)}:
        assert direct(B,r,0,k,q)==(not(q>a or(q==a and ai))),(B,r,k,q,a,b,ai,bi)
        assert direct(B,r,1,k,q)==(q<b or(q==b and bi)),(B,r,k,q,a,b,ai,bi)
        checks+=2
    if k==3 and a==b and ai and bi:witnesses.append((B,r,a))
    direct.cache_clear()
assert checks==136
assert ((1,0,8,3,5),2,F(0)) in witnesses
print('independent comparisons',checks,'exact nim3 witnesses',witnesses)
