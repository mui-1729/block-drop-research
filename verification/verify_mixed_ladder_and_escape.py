from functools import lru_cache as C
from itertools import combinations_with_replacement
import sys
sys.setrecursionlimit(10000)
nodes=[]
@C(None)
def node(l,r):
    i=len(nodes);nodes.append((l,r));return i
def F(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=F()
@C(None)
def I(k):return z if k==0 else F([I(k-1)]) if k>0 else F([],[I(k+1)])
@C(None)
def le(g,h):return not any(le(h,x) for x in nodes[g][0]) and not any(le(x,g) for x in nodes[h][1])
def rel(a,b):return '=' if le(a,b) and le(b,a) else '<' if le(a,b) else '>' if le(b,a) else '?'
@C(None)
def add(g,h):
    if g>h:return add(h,g)
    if g==z:return h
    return F([add(x,h) for x in nodes[g][0]]+[add(g,x) for x in nodes[h][0]], [add(x,h) for x in nodes[g][1]]+[add(g,x) for x in nodes[h][1]])
@C(None)
def neg(g):return F([neg(x) for x in nodes[g][1]],[neg(x) for x in nodes[g][0]])
@C(None)
def L(k,j):return z if j==0 else F([L(k,j-1)],[F([z],[I(-k)])])
@C(None)
def total(t):return z if not t else add(L(*t[0]),total(t[1:]))
def key(t):
    return tuple((len(a),*a) for k in range(1,4) for a in [tuple(j for i,j in t if i==k)])
for K,J,N in [(2,3,3),(3,2,2)]:
    ts=[t for n in range(N+1) for t in combinations_with_replacement([(k,j) for k in range(1,K+1) for j in range(1,J+1)],n)]
    ts.sort(key=key);count=0
    for i,x in enumerate(ts):
        for y in ts[i:]:
            assert rel(total(x),total(y))==('=' if x==y else '<'),(x,y,rel(total(x),total(y)))
            count+=1
    print('mixed',K,J,N,len(ts),count,flush=True)
@C(None)
def Q(k,j):return F([z],[I(-k)]) if j==0 else F([z],[Q(k,j-1)])
def expected(k,j,l,p):
    if j==p:return '=' if k==l else '>' if k<l else '<'
    if j>p:return {'<':'>','>':'<','?':'?'}[expected(l,p,k,j)]
    if p-j>=2:return '<'
    return '<' if k>l else '?'
count=0
for k in range(0,7):
    for l in range(0,7):
        for j in range(1,9):
            for p in range(1,9):
                assert rel(Q(k,j),Q(l,p))==expected(k,j,l,p),(k,j,l,p);count+=1
print('escape comparisons',count,flush=True)
@C(None)
def G3(a,b,c):
    x=(a,b,c);left=[];right=[]
    for i in range(3):
        if x[i]>=3:
            y=list(x);y[i]-=3;left.append(G3(*y))
    if min(x)>=1:right.append(G3(*([min(x)-1]*3)))
    for i in (0,1):
        m=min(x[i:i+2])
        if m>=2:
            y=list(x);y[i:i+2]=[m-2]*2;g=G3(*y);left.append(g);right.append(g)
    return F(left,right)
count=0
for k in range(7):
    for j in range(1,9):
        assert rel(G3(3*(j+1),1,3*k+1),neg(Q(k,j)))=='=',(k,j);count+=1
print('escape realization',count,flush=True)
