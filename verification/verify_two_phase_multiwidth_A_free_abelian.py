"""Direct ordinary-move checks of signed multiwidth A/Z composition.
Run python verification/verify_two_phase_multiwidth_A_free_abelian.py 1 2
and python verification/verify_two_phase_multiwidth_A_free_abelian.py 1 2 3
The widths are numerator units of 1/8 (all are <1/2).
C and -C remain explicit atoms, not reduced by the new response lemma.
"""
from functools import lru_cache, reduce
from itertools import product
from operator import xor
import sys
width=tuple(map(int,sys.argv[1:])) or (1,2)
assert width in ((1,2),(1,2,3))
N=len(width); DEN=8
X=[reduce(xor,(d for d in range(4) if i>>d&1),0) for i in range(16)]
zero=(0,)*N
@lru_cache(None)
def win(A,C,j,q,I,k,p):
    ds=[a for a,i in reversed(list(zip(width,I))) if i.bit_count()%2]
    delta=sum((-1)**i*a for i,a in enumerate(ds))
    if q>DEN*sum(max(c,0) for c in C)+delta:return True
    if q< -DEN*sum(max(-c,0) for c in C)-delta:return False
    goal=not p
    def upd(t,i,d):return t[:i]+(t[i]+d,)+t[i+1:]
    def zmove(i):return I[:i]+(I[i]^15,)+I[i+1:]
    def test(a,c,jj,qq,ii,kk):return win(a,c,jj,qq,ii,kk,1-p)==goal
    for i,x in enumerate(A):
        if not x:continue
        s=1 if x>0 else -1
        if test(upd(A,i,-s),upd(C,i,s) if p==(x>0) else C,j,q,I,k):return goal
    for i,x in enumerate(C):
        if not x:continue
        s=1 if x>0 else -1; c=upd(C,i,-s)
        if p==(x>0):
            if test(A,c,j,q-DEN*s,I,k):return goal
        else:
            if test(A,c,j,q,I,k) or test(A,c,j,q,zmove(i),k^X[I[i]]):return goal
    if j and test(A,C,j-(1 if j>0 else -1),q,I,k^int((p==1)==(j>0))):return goal
    for i,(a,mask) in enumerate(zip(width,I)):
        for d in range(4):
            if mask>>d&1 and test(A,C,j,q+(a if not p else -a),I[:i]+(mask^(1<<d),)+I[i+1:],k^(d if p else 0)):return goal
    for l in range(k):
        if test(A,C,j,q,I,l):return goal
    if q%DEN:
        step=q&-q
        if test(A,C,j,q+(-step if not p else step),I,k):return goal
    elif (not p and q>0) or (p and q<0):
        if test(A,C,j,q+(-DEN if not p else DEN),I,k):return goal
    return not goal

def expected(A,I,k):
    pos=any(x>0 for x in A);neg=any(x<0 for x in A)
    if any(I) or k or (pos and neg):return (True,False)
    if pos:return (True,True)
    if neg:return (False,False)
    return (False,True)
def check(A,I,j,k,expected):
    got=tuple(win(A,zero,j,0,I,k,p) for p in range(2))
    assert got==expected,(A,I,j,k,got,expected)
def pure(A,j,k):
    if any(x<0 for x in A):
        a,b=pure(tuple(-x for x in A),-j,k);return not b,not a
    if j>=1:return True,True
    if j==0:return True,k==0
    if j==-1:return k==1,False
    return False,False
if __name__=='__main__':
    if N==2:
        ct=pc=bc=0
        for A in product(range(-2,3),repeat=N):
            for I,k in product(product((0,15),repeat=N),range(4)):
                check(A,I,0,k,expected(A,I,k));ct+=2
            if any(A) and (all(x>=0 for x in A) or all(x<=0 for x in A)):
                for j,k in product(range(-2,3),range(4)):
                    check(A,zero,j,k,pure(A,j,k));pc+=2
            if any(A):
                if all(x>=0 for x in A):
                    for I,k in product(product((0,15),repeat=N),range(4)):
                        assert not win(A,zero,-1,0,I,k,1);bc+=1
                elif all(x<=0 for x in A):
                    for I,k in product(product((0,15),repeat=N),range(4)):
                        assert win(A,zero,1,0,I,k,0);bc+=1
            win.cache_clear()
        assert (ct,pc,bc)==(800,640,256)
        print(width,'signed cold',ct,'same-sign up',pc,'one-sided',bc,flush=True)
    else:
        ct=0
        for A in [(1,-1,1),(-1,1,-1),(1,1,1),(-1,-1,-1),(1,0,-1),(0,1,-1)]:
            for I in [zero,(15,0,0),(0,15,0),(0,0,15)]:
                for k in range(2):
                    check(A,I,0,k,expected(A,I,k));ct+=2
            win.cache_clear()
        assert ct==96
        print(width,'signed cold',ct,flush=True)
