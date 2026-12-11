from functools import lru_cache as C
from itertools import combinations_with_replacement, product
from collections import Counter
import sys
sys.setrecursionlimit(10000)
N=[]
@C(None)
def node(l,r):
    i=len(N);N.append((l,r));return i
def F(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=F(); s=F([z],[z]); minus=F([],[z]); one=F([z])
@C(None)
def add(a,b):
    if a>b:return add(b,a)
    if a==z:return b
    return F([add(x,b) for x in N[a][0]]+[add(a,x) for x in N[b][0]], [add(x,b) for x in N[a][1]]+[add(a,x) for x in N[b][1]])
@C(None)
def neg(a):return F([neg(x) for x in N[a][1]],[neg(x) for x in N[a][0]])
@C(None)
def le(a,b):return not any(le(b,x) for x in N[a][0]) and not any(le(x,a) for x in N[b][1])
def rel(a,b):return '=' if le(a,b) and le(b,a) else '<' if le(a,b) else '>' if le(b,a) else '?'
@C(None)
def v(t,b):return add(t,s) if b else t
@C(None)
def L(t,b,j):return z if not j else F([L(t,b,j-1)],[F([z],[v(t,b)])])
@C(None)
def total(t,ts):return z if not ts else add(L(t,*ts[0]),total(t,ts[1:]))
def key(ts,b):
    x=tuple(j for a,j in ts if a==b);return (len(x),x)
def pred(a,b):
    aa=[key(a,i) for i in range(2)];bb=[key(b,i) for i in range(2)]
    return '=' if aa==bb else '<' if all(x<=y for x,y in zip(aa,bb)) else '>' if all(x>=y for x,y in zip(aa,bb)) else '?'
# t is the negative number -1, -2, or -1/2 (canonical form).
for name,t,J,K in [('1',minus,3,3),('2',F([],[minus]),2,3),('1/2',F([minus],[z]),2,3)]:
    ts=[u for k in range(K+1) for u in combinations_with_replacement([(i,j) for i in range(2) for j in range(1,J+1)],k)]
    count=0;signs=Counter();stars=0
    for i,a in enumerate(ts):
        for b in ts[i:]:
            g,h=total(t,a),total(t,b)
            r=rel(g,h);assert r==pred(a,b),(name,a,b,r,pred(a,b));signs[r]+=1;count+=1
            # X-Y is fuzzy with star iff X is fuzzy with Y+star.
            assert rel(g,add(h,s))=='?',(name,a,b);stars+=1
    print(f't={name}: sums={len(ts)} comparisons={count} star={stars} outcomes={dict(signs)}',flush=True)
@C(None)
def G2(a,b):
    if a>b:return G2(b,a)
    left=[];right=[]
    if a>=3:left.append(G2(a-3,b))
    if b>=3:left.append(G2(a,b-3))
    if a>=2:
        g=G2(a-2,a-2);left.append(g);right.append(g)
    return F(left,right)
@C(None)
def G3(a,b,c):
    x=(a,b,c);l=[];r=[]
    for i in range(3):
        if x[i]>=3:
            y=list(x);y[i]-=3;l.append(G3(*y))
    if min(x)>=1:r.append(G3(*([min(x)-1]*3)))
    for i in (0,1):
        m=min(x[i:i+2])
        if m>=2:
            y=list(x);y[i:i+2]=[m-2]*2;g=G3(*y);l.append(g);r.append(g)
    return F(l,r)
count=0
for m,start in [(5,10),(6,9)]:
    for M in range(start,101):
        j=(M-7)//3 if m==5 else M//3-2
        assert rel(G2(m,M),add(one,L(minus,m-5,j)))=='=',(m,M);count+=1
print('original width-two equality:',count)
assert rel(G3(6,1,4),neg(L(minus,0,1)))=='='
assert rel(G3(1,1,1),minus)=='='
assert rel(G2(2,2),s)=='='
print('original width-three and star equalities: 3')
# cancellation context: positive color 1 and negative color 0.
# -L(1,0,1) from G3(6,1,4); positive from G2(6,9)-1.
assert rel(add(add(G2(6,9),G3(1,1,1)),G3(6,1,4)),z)=='?'
assert rel(add(add(add(G2(6,9),G3(1,1,1)),add(G2(6,9),G3(1,1,1))),G3(6,1,4)),z)=='?'
print('original mixed cancellation outcomes: 2')
print('all assertions passed')
