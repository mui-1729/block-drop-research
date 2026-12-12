# Ordinary-move verification for arbitrary nimber decorated switches at one width.
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from random import Random

def normalize(A,k):
    I=set()
    for u,v in A:
        k^=u; d=u^v
        if d in I:
            I.remove(d); k^=d
        else:
            I.add(d)
    return tuple(sorted(I)),k

def formula(a,A,q,k):
    I,k=normalize(A,k)
    if len(I)%2==0:
        if q>0:return True,True
        if q<0:return False,False
        if I or k:return True,False
        return False,True
    if q>a:return True,True
    if q< -a:return False,False
    if -a<q<a:return True,False
    if q==a:return True,not(len(I)==1 and k==I[0])
    return len(I)==1 and k==0,False

@lru_cache(None)
def direct(a,A,q,k,p):
    # Independent ordinary moves on original atoms, no coefficient normalization.
    opts=[]
    for i,(u,v) in enumerate(A):
        opts.append(direct(a,A[:i]+A[i+1:],q+(a if p==0 else -a),k^(u if p==0 else v),1-p))
    opts.extend(direct(a,A,q,j,1-p) for j in range(k))
    if q.denominator==1:
        if (p==0 and q>0) or (p==1 and q<0):
            opts.append(direct(a,A,q+(-1 if p==0 else 1),k,1-p))
    else:
        opts.append(direct(a,A,q+F(-1 if p==0 else 1,q.denominator),k,1-p))
    return (any if p==0 else all)(opts)

def check(a,A,q,k):
    A=tuple(sorted(A))
    got=tuple(direct(a,A,q,k,p) for p in (0,1))
    assert got==formula(a,A,q,k),(a,A,q,k,got,formula(a,A,q,k))

if __name__=='__main__':
    count=0
    for a in (F(1,4),F(1,2),F(1)):
        for m in range(5):
            for I in combinations(range(4),m):
                A=tuple((0,d) for d in I)
                for q,k in product((-2*a,-a,-a/2,F(0),a/2,a,2*a),range(8)):
                    check(a,A,q,k);count+=2
        direct.cache_clear()
    rng=Random(1729)
    for i in range(180):
        a=rng.choice((F(1,4),F(1,2),F(1)))
        A=tuple((rng.randrange(4),rng.randrange(4)) for _ in range(rng.randrange(7)))
        for q,k in product((-a,F(0),a),range(4)):
            check(a,A,q,k);count+=2
        direct.cache_clear()
    print('ordinary-move hand comparisons',count,'mismatch 0',flush=True)
