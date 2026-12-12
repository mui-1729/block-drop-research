from functools import lru_cache as C
from fractions import Fraction
import sys
sys.setrecursionlimit(10000)
N=[]
@C(None)
def node(l,r):
    i=len(N);N.append((l,r));return i
def F(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=F();s=F([z],[z]);minus=F([],[z]);one=F([z]);hot=F([z],[minus])
@C(None)
def num(x):
    x=Fraction(x)
    if not x:return z
    if x.denominator==1:return F([num(x-1)]) if x>0 else F([],[num(x+1)])
    d=Fraction(1,x.denominator)
    return F([num(x-d)],[num(x+d)])
@C(None)
def le(g,h):return not any(le(h,x) for x in N[g][0]) and not any(le(x,g) for x in N[h][1])
def eq(g,h):return le(g,h) and le(h,g)
def lt(g,h):return le(g,h) and not le(h,g)
def fuzzy(g,h):return not le(g,h) and not le(h,g)
@C(None)
def G(x):
    if x[::-1]<x:return G(x[::-1])
    l=[];r=[]
    for i,a in enumerate(x):
        if a>=3:
            y=list(x);y[i]-=3;l.append(G(tuple(y)))
    for k in (2,3):
        for i in range(len(x)-k+1):
            m=min(x[i:i+k]);d=4-k
            if m>=d:
                y=x[:i]+(m-d,)*k+x[i+k:];g=G(y);r.append(g)
                if k==2:l.append(g)
    return F(l,r)
@C(None)
def T(j):return s if not j else F([T(j-1)],[z])
def f(x):return T(x//3-1) if x%3==0 else num(Fraction(-1,2**(x//3)))
# Independently specified formulas, not using G to compute the options.
c=0
for x in range(1,121):
    assert eq(G((1,1,x)),f(x)),x;c+=1
print('square-free one-column exit equalities:',c,flush=True)
c=0
for a in range(2,46):
    for b in range(a,61):
        k=a//3+b//3
        expected=F([num(k)],[hot,f(a),f(b)]) if a>=3 else F([num(b//3)],[minus])
        assert eq(G((a,3,b)),expected),(a,b);c+=1
print('central-three exact equalities:',c,flush=True)
c=d=0
for m in range(4,41):
    for M in range(m,61):
        g=G((1,m,M));assert lt(g,z),(m,M)
        assert (fuzzy(g,s) if m<=5 else lt(g,s)),(m,M);c+=1
        for j in range(9):
            assert lt(num(Fraction(-1,2**j)),g),(m,M,j);d+=1
print('end-one sign/star cases:',c,'negative dyadic bounds:',d,flush=True)
c=d=0
for b in range(2,31):
    for a in range(2,41):
        g=G((2,b,a));k=a//3
        for x in [Fraction(-1),Fraction(k),Fraction(k-1,2)]:
            assert -1<=x<=k and fuzzy(g,num(x)),(b,a,x);c+=1
        for j in range(7):
            e=Fraction(1,2**j)
            assert lt(num(-1-e),g) and lt(g,num(k+e)),(b,a,j);d+=2
print('end-two interior rational comparisons:',c,'outer rational bounds:',d,flush=True)
print('all assertions passed; nodes:',len(N),flush=True)
