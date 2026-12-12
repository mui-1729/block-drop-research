"""Check geometric classification and exact values in all 160 alternating-safe four-square masks.
Run python verification/verify_two_phase_four_alternating_safe.py
"""
from verify_two_phase_rectangle_clear_free import stable,moves,two
from itertools import product
from collections import Counter
from functools import lru_cache

@lru_cache(None)
def alt(B,p):
    return stable(B) and all(alt(C,1-p) for (i,w),C in moves(B,4) if w!=(3 if p==0 else 1))
def clear(B):
    d=[0]*4
    for i,x in enumerate(B):
        y=x&(x>>1)&(x>>2)&(x>>3);d[i]=y|(y<<1)|(y<<2)|(y<<3)
    y=B[0]&B[1]&B[2]&B[3]
    d=[x|y for x in d]
    if not any(d):return None
    return tuple((1<<(x&~z).bit_count())-1 for x,z in zip(B,d))
def resolve(B,r):
    while r and (C:=clear(B)) is not None:B=C;r-=1
    return B,r
@lru_cache(None)
def W(B,r,p,k,e,s=0):
    # Left win in G+k+e*+s*{1|0}, s is 0 or 1. +T cancels {0|-1}.
    vals=[W(*resolve(C,r),1-p,k,e,s) for (i,w),C in moves(B,4) if w!=(3 if p==0 else 1)]
    if e:vals.append(W(B,r,1-p,k,0,s))
    if s:vals.append(W(B,r,1-p,k+(1 if p==0 else 0),e,0))
    if (p==0 and k>0) or (p==1 and k<0):vals.append(W(B,r,1-p,k+(1 if p else -1),e,s))
    return (any if p==0 else all)(vals)
def cls(B):
    if min(B,B[::-1]) in [(0,2,m,0) for m in (10,11)]+[(0,m,0,2) for m in (10,11)]:return 'Ib'
    if min(B,B[::-1]) in [(2,2,2,m) for m in (8,9)]:return 'II'
    z=[i for i,b in enumerate(B) if b==0]
    if len(z)==2 and z[1]-z[0]>=2:
        y=[B[i] for i in range(4) if i not in z]
        if all(b.bit_length()>=3 for b in y) and any(B[i]>=8 for i in (1,2)) and (y[0]&y[1]&7):return 'Ia'
    return None

def main():
    ct=Counter();cases=[];gct=Counter();checks=0
    for B in product(range(16),repeat=4):
        if not stable(B):continue
        ty=cls(B)
        assert (ty is not None)==(not two(B,4) and alt(B,0) and alt(B,1)),(B,ty)
        if ty is None:continue
        cases.append((B,ty));ct[ty]+=1
    for B,ty in cases:
        if ty=='Ia':
            D=tuple(7 if x==0 else x for x in B);C=clear(D);E=clear(C);c=None if E is None else min(E,E[::-1])
            ranges={(0,0,0,0):range(2,10),(1,0,0,1):range(3,13),(0,1,0,1):(4,5,6,8)}
            rs=ranges.get(c,());gct[c if c in ranges else None]+=1
        for r in range(18):
            if ty=='Ia':q=2 if r==0 or r in rs else 1;e=s=0;k=-q
            elif ty=='Ib':k=-1;e=1;s=0
            else:
                m=max(B);isstar=(r==1 if m==8 else 1<=r<=9)
                k=0;e=int(isstar);s=int(not isstar)
            assert not W(B,r,0,k,e,s) and W(B,r,1,k,e,s),(B,ty,r,k,e,s)
            checks+=2
    print('classification',ct,'Ia groups',gct,'exact comparisons',checks,'cache',W.cache_info())
    assert ct=={'Ia':148,'Ib':8,'II':4}
    assert gct=={(0,0,0,0):39,(1,0,0,1):11,(0,1,0,1):14,None:84}
    assert checks==5760

if __name__=='__main__':main()
