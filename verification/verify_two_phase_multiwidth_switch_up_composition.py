"""Independent ordinary-move verification of mixed up/switch composition."""
from functools import lru_cache
from fractions import Fraction as F
from itertools import product
from random import Random

def norm(A,k):
    I=set()
    for a,u,v in A:
        k^=u;t=(a,u^v)
        if t in I:I.remove(t);k^=t[1]
        else:I.add(t)
    return tuple(sorted(I)),k
def widths(I):
    s=set()
    for a,d in I:
        if a in s:s.remove(a)
        else:s.add(a)
    return sorted(s,reverse=True)
@lru_cache(None)
def delta(I):
    return sum((a if i%2==0 else -a for i,a in enumerate(widths(I))),F(0))
def xor(I):
    k=0
    for a,d in I:k^=d
    return k
@lru_cache(None)
def direct(A,q,j,k,p):
    vals=[direct(A[:i]+A[i+1:],q+(a if p==0 else -a),j,k^(u if p==0 else v),1-p) for i,(a,u,v) in enumerate(A)]
    if j:vals.append(direct(A,q,j-(1 if j>0 else -1),k^int((p==1)==(j>0)),1-p))
    vals.extend(direct(A,q,j,l,1-p) for l in range(k))
    if q.denominator==1:
        if (p==0 and q>0) or (p==1 and q<0):vals.append(direct(A,q+(-1 if p==0 else 1),j,k,1-p))
    else:vals.append(direct(A,q+F(-1 if p==0 else 1,q.denominator),j,k,1-p))
    return (any if p==0 else all)(vals)
@lru_cache(None)
def formula(I,q,j,k):
    D=delta(I)
    if q>D:return True,True
    if q< -D:return False,False
    if -D<q<D:return True,False
    if j<0:
        x,y=formula(I,-q,-j,k^xor(I));return not y,not x
    if j>=2:return True,q>=0
    if not D:
        if j==0:return (True,False) if I or k else (False,True)
        if not I:return True,k!=1
        return True,all(formula(I[:i]+I[i+1:],-a,1,k^d)[0] for i,(a,d) in enumerate(I))
    if q==D:
        return True,all(formula(I[:i]+I[i+1:],q-a,j,k^d)[0] for i,(a,d) in enumerate(I))
    assert q==-D
    return any(formula(I[:i]+I[i+1:],q+a,j,k)[1] for i,(a,d) in enumerate(I)),False

@lru_cache(None)
def exceptions(I):
    P=widths(I)
    if not I:return frozenset((1,)),frozenset()
    plus=frozenset().union(*(frozenset(k^d for k in exceptions(I[:i]+I[i+1:])[1])
                              for i,(a,d) in enumerate(I) if not P or a>=P[0]))
    minus=frozenset.intersection(*(exceptions(I[:i]+I[i+1:])[0]
                                  for i,(a,d) in enumerate(I) if a>=P[0])) if P else frozenset()
    return plus,minus

if __name__=='__main__':
    atoms=[(a,0,d) for a in (F(1,2),F(1),F(2)) for d in range(2)]
    ct=0
    for m in range(1<<len(atoms)):
        A=tuple(a for i,a in enumerate(atoms) if m>>i&1);I,k0=norm(A,0);D=delta(I)
        for q,j,k in product({-D,D,F(0),D+F(1,4),-D-F(1,4)},range(-3,4),range(4)):
            v=tuple(direct(A,q,j,k,p) for p in range(2));f=formula(I,q,j,k)
            assert v==f,(A,q,j,k,v,f)
            ct+=2
        direct.cache_clear()
    print('all comparisons',ct,flush=True)
    rng=Random(1729);ct2=0
    for _ in range(100):
        A=tuple(sorted((rng.choice((F(1,4),F(1,2),F(1))),rng.randrange(4),rng.randrange(4)) for i in range(rng.randrange(6))))
        for j,k in product((-3,-2,-1,0,1,2,3),range(4)):
            I,l=norm(A,k);D=delta(I)
            for q in {-D,D,F(0)}:
                v=tuple(direct(A,q,j,k,p) for p in range(2));f=formula(I,q,j,l)
                assert v==f,(A,q,j,k,v,f)
                ct2+=2
        direct.cache_clear()
    print('random comparisons',ct2,flush=True)
    assert (ct,ct2)==(17024,13216)
    atoms=[(a,d) for a in (F(1,2),F(1),F(2)) for d in range(3)]
    ct3=0
    for m in range(1<<len(atoms)):
        I=tuple(a for i,a in enumerate(atoms) if m>>i&1);D=delta(I)
        A,B=exceptions(I)
        for k in range(8):
            assert (k in A)==(not formula(I,D,1,k)[1]),(I,k,A)
            assert (k in B)==(not formula(I,-D,1,k)[0]),(I,k,B)
            ct3+=2
    assert ct3==8192
    print('exception-set comparisons',ct3,flush=True)
