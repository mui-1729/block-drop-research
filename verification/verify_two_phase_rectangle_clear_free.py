"""Independent two-move clearance and exact rectangle value checks.
Run python verification/verify_two_phase_rectangle_clear_free.py
"""
from functools import lru_cache
from itertools import product
from random import Random
from collections import Counter
from fractions import Fraction as F

def stable(B):
    return not any(x&(x>>1)&(x>>2)&(x>>3) for x in B) and not any(B[i]&B[i+1]&B[i+2]&B[i+3] for i in range(len(B)-3))
def moves(B,h):
    t=[x.bit_length() for x in B]
    for w,d in ((1,3),(2,2),(3,1)):
        for i in range(len(B)-w+1):
            a=max(t[i:i+w]);b=a+d
            if b<=h:yield (i,w),B[:i]+tuple(x|(((1<<d)-1)<<a) for x in B[i:i+w])+B[i+w:]
@lru_cache(None)
def safe(B,h):
    return stable(B) and all(safe(C,h) for _,C in moves(B,h))
def two(B,h):
    for _,C in moves(B,h):
        if not stable(C):return False
        if any(not stable(D) for _,D in moves(C,h)):return False
    return True

def value(B,h):
    assert stable(B) and two(B,h)
    fs=[a for a,_ in moves(B,h)]
    vs=[i for i,w in fs if w==1];ss=[i for i,w in fs if w==2];hs=[i for i,w in fs if w==3]
    if h==5 and hs and vs:
        if ss:
            assert len(B)==4 and len(vs)==len(ss)==1 and (vs[0],ss[0]) in [(0,2),(3,0)],(B,h,vs,ss)
            return F(0),0,1
        m=len(vs)
        if vs[-1]-vs[0]<=2:return -F(1,2**m),0,0
        if m==2:return F(0),0,0
        assert len(B)==5 and vs==[0,2,4]
        return F(1,2),0,0
    def inter(a,b):return a[0]<b[0]+b[1] and b[0]<a[0]+a[1]
    s=set(fs);q=0;e=0
    while s:
        a=s.pop();g={a};todo=[a]
        while todo:
            x=todo.pop()
            for y in list(s):
                if inter(x,y):s.remove(y);g.add(y);todo.append(y)
        assert all(inter(a,b) for a in g for b in g),(B,h,g)
        L=any(w<=2 for i,w in g);R=any(w>=2 for i,w in g)
        if L and R:e^=1
        else:q+=1 if L else -1
    return F(q),e,0
@lru_cache(None)
def diff(B,h,q,e,z,p):
    # Left-win bit in G - q + e* - z T, where -T={0|-1}.
    vals=[diff(C,h,q,e,z,1-p) for (i,w),C in moves(B,h) if w!=(3 if p==0 else 1)]
    if e:vals.append(diff(B,h,q,0,z,1-p))
    if z:vals.append(diff(B,h,q+(1 if p else 0),e,0,1-p))
    if q.denominator==1:
        if (p==0 and q<0) or (p==1 and q>0):vals.append(diff(B,h,q+(1 if p==0 else -1),e,z,1-p))
    else:vals.append(diff(B,h,q+F(1 if p==0 else -1,q.denominator),e,z,1-p))
    return (any if p==0 else all)(vals)
def check(boards,h):
    ct=Counter();types=Counter();example={}
    for B in boards:
        if not stable(B):continue
        ct['stable']+=1
        sf=two(B,h)
        assert sf==safe(B,h),(B,h,sf)
        if not sf:continue
        ct['safe']+=1
        q,e,z=value(B,h);types[q,e,z]+=1;example[q,e,z]=B
        assert not diff(B,h,q,e,z,0) and diff(B,h,q,e,z,1),(B,h,q,e,z)
        ct['exact comparisons']+=2
    print(h,ct,'types',types,'switch example',example.get((F(0),0,1)),flush=True)
    safe.cache_clear();diff.cache_clear()
    return ct,types
if __name__=='__main__':
    rng=Random(1729)
    c,t=check(product(range(16),repeat=4),4)
    assert c=={'stable':41503,'safe':21164,'exact comparisons':42328}
    c,t=check(product(range(32),repeat=4),5)
    assert c=={'stable':556481,'safe':261040,'exact comparisons':522080}
    assert t[F(0),0,1]==28
    for w,h,c in [(5,5,100000),(7,4,30000),(8,5,30000),(8,6,30000),(10,7,30000)]:
        check((tuple(rng.randrange(1<<h) for _ in range(w)) for _ in range(c)),h)
    B=(4,4,8,0)
    assert value(B,5)==(F(0),0,1) and safe(B,5)
    assert not diff(B,5,F(0),0,1,0) and diff(B,5,F(0),0,1,1)
    print('explicit switch',B,value(B,5),flush=True)
