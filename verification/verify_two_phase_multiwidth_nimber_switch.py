"""Independent ordinary-move checks for multiwidth nimber-decorated switches."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from random import Random

def normalize(A,k):
    I=set()
    for a,u,v in A:
        k^=u; t=(a,u^v)
        if t in I: I.remove(t);k^=t[1]
        else:I.add(t)
    return tuple(sorted(I)),k

def odd_widths(I):
    s=set()
    for a,d in I:
        if a in s:s.remove(a)
        else:s.add(a)
    return sorted(s,reverse=True)

def delta(I):return sum((a if i%2==0 else -a for i,a in enumerate(odd_widths(I))),F(0))

def nx(I):
    k=0
    for a,d in I:k^=d
    return k

@lru_cache(None)
def boundary(I,k):
    P=odd_widths(I)
    if not P:return not I and k==0
    s=P[0]
    return not any(boundary(I[:i]+I[i+1:],k^nx(I)) for i,(a,d) in enumerate(I) if a>=s)

def formula(A,q,k):
    I,k=normalize(A,k);D=delta(I)
    if q>D:return True,True
    if q< -D:return False,False
    if D==0:
        return (False,True) if not I and k==0 else (True,False)
    if -D<q<D:return True,False
    if q==D:return True,boundary(I,k)
    return not boundary(I,k^nx(I)),False

@lru_cache(None)
def direct(A,q,k,p):
    vals=[direct(A[:i]+A[i+1:],q+(a if p==0 else -a),k^(u if p==0 else v),1-p) for i,(a,u,v) in enumerate(A)]
    vals.extend(direct(A,q,j,1-p) for j in range(k))
    if q.denominator==1:
        if (p==0 and q>0) or (p==1 and q<0):vals.append(direct(A,q+(-1 if p==0 else 1),k,1-p))
    else:
        vals.append(direct(A,q+F(-1 if p==0 else 1,q.denominator),k,1-p))
    return (any if p==0 else all)(vals)

def check(A,q,k):
    A=tuple(sorted(A)); g=(direct(A,q,k,0),direct(A,q,k,1));f=formula(A,q,k)
    assert g==f,(A,q,k,g,f)

@lru_cache(None)
def exception_set(I):
    P=odd_widths(I)
    if not P:return frozenset() if I else frozenset((0,))
    children=[exception_set(I[:i]+I[i+1:]) for i,(a,d) in enumerate(I) if a>=P[0]]
    S=(frozenset.union if len(I)%2 else frozenset.intersection)(*children)
    return frozenset(k^nx(I) for k in S)

if __name__=='__main__':
    ct=0; widths=(F(1,4),F(1,2),F(1)); atoms=[(a,0,d) for a in widths for d in range(2)]
    for m in range(1<<len(atoms)):
        A=tuple(a for i,a in enumerate(atoms) if m>>i&1)
        D=delta(normalize(A,0)[0]); qs={F(0),D,-D,D+F(1,8),-D-F(1,8),D/2,-D/2}
        for q,k in product(qs,range(4)):
            check(A,q,k);ct+=2
    print('all subsets',ct,'cache',direct.cache_info(),flush=True)
    direct.cache_clear();rng=Random(1729);rct=0
    for i in range(150):
        A=tuple((rng.choice(widths),rng.randrange(4),rng.randrange(4)) for _ in range(rng.randrange(7)))
        D=delta(normalize(A,0)[0]);qs={F(0),D,-D,D+F(1,8),-D-F(1,8)}
        for q,k in product(qs,range(4)):
            check(A,q,k);rct+=2
        direct.cache_clear()
    print('random original atoms',rct,'total',ct+rct,'boundary',boundary.cache_info(),flush=True)
    assert (ct,rct)==(3328,5376)
    atoms=[(a,d) for a in widths for d in range(3)]
    count=0
    for m in range(1<<len(atoms)):
        I=tuple(a for i,a in enumerate(atoms) if m>>i&1)
        W=exception_set(I)
        for k in range(8):
            assert boundary(I,k)==((k in W)^bool(len(I)%2)),(I,k,W)
            count+=1
    assert count==4096
    print('finite exception-set comparisons',count,'cache',exception_set.cache_info(),flush=True)
