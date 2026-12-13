"""Finite certificate and explicit-C oracle for A + up + four decorated switches.
Units are quarters. n is nonnegative; negative n follows by negation.
"""
from functools import lru_cache, reduce
from operator import xor
from itertools import product

X=[reduce(xor,(d for d in range(4) if I>>d&1),0) for I in range(16)]

@lru_cache(None)
def reduced(n,j,q,I,k,p):
    d=I.bit_count()%2
    if q>d:return True
    if q< -d:return False
    if p==0 and q==d and d:return True
    if p==1 and q==-d and d:return False
    v=[]
    if n:
        if not p:v.append(reduced(n-1,j,q,I,k,1))
        else:v.append(reduced(n-1,j,q,I,k,1) or
                      reduced(n-1,j,q,I^15,k^X[I],1))
    if j:v.append(reduced(n,j-(1 if j>0 else -1),q,I,k^int((p==1)==(j>0)),1-p))
    v.extend(reduced(n,j,q,I,l,1-p) for l in range(k))
    for i in range(4):
        if I>>i&1:v.append(reduced(n,j,q+(1 if not p else -1),I^(1<<i),k^(i if p else 0),1-p))
    return (any if not p else all)(v)

@lru_cache(None)
def direct(n,c,j,q,I,k,p):
    # c counts explicit C atoms, never reduced to a two-hand formula.
    d=I.bit_count()%2
    if q>4*c+d:return True
    if q< -d:return False
    v=[]
    if n:v.append(direct(n-1,c+(p==1),j,q,I,k,1-p))
    if c:
        if not p:
            v.append(direct(n,c-1,j,q,I,k,1))
            v.append(direct(n,c-1,j,q,I^15,k^X[I],1))
        else:v.append(direct(n,c-1,j,q-4,I,k,0))
    if j:v.append(direct(n,c,j-(1 if j>0 else -1),q,I,k^int((p==1)==(j>0)),1-p))
    v.extend(direct(n,c,j,q,I,l,1-p) for l in range(k))
    for i in range(4):
        if I>>i&1:v.append(direct(n,c,j,q+(1 if not p else -1),I^(1<<i),k^(i if p else 0),1-p))
    if q%4:
        step=2 if q%2==0 else 1
        v.append(direct(n,c,j,q+(-step if not p else step),I,k,1-p))
    elif (not p and q>0) or (p and q<0):
        v.append(direct(n,c,j,q+(-4 if not p else 4),I,k,1-p))
    return (any if not p else all)(v)

def boundary(K):
    for j,I,k,p in product(range(-2,3),range(16),range(K),range(2)):
        for q in ({-1,1} if I.bit_count()%2 else {0}):
            yield j,q,I,k,p

if __name__=='__main__':
    states=list(boundary(12))
    assert len(states)==2880
    for n in range(3):
        for j,q,I,k,p in states:
            if k>=4:assert reduced(n,j,q,I,k,p)==reduced(n,j,q,I,4,p)
            if j==2:assert reduced(n,j,q,I,k,p)==(not p or q>=0)
            if j==-2:assert reduced(n,j,q,I,k,p)==(not p and q>0)
    for j,q,I,k,p in states:
        assert reduced(1,j,q,I,k,p)==reduced(2,j,q,I,k,p)
        if not p:assert (reduced(1,j,q,I,k,0),reduced(1,j,q,I,k,1))!=(False,True)
    print('finite tail/outer coordinates',3*len(states),'fixed point coordinates',len(states))
    checks=0
    for n in range(3):
        for j,q,I,k,p in boundary(8):
            assert direct(n,0,j,q,I,k,p)==reduced(n,j,q,I,k,p)
            checks+=1
    assert checks==5760
    print('direct comparisons',checks,direct.cache_info())
    for n in range(1,8):
        for j,k in product(range(-5,3),range(8)):
            for I in (0,15):
                want=(True,True) if j>=1 else (False,False) if j<=-2 else (
                    (True,k==0) if not I else (True,False)) if j==0 else (
                    (k==1,False) if not I else (False,False))
                assert tuple(reduced(n,j,0,I,k,p) for p in range(2))==want
    print('cold closed forms verified through n=7')
