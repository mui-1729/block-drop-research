from functools import lru_cache as C
from itertools import product
import sys
sys.setrecursionlimit(20000)
nodes=[]
@C(None)
def node(l,r):
    i=len(nodes);nodes.append((l,r));return i
def F(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=F();o=F([z]);s=F([z],[z]);neg=F([],[z])
@C(None)
def le(g,h):return not any(le(h,x) for x in nodes[g][0]) and not any(le(x,g) for x in nodes[h][1])
def eq(g,h):return le(g,h) and le(h,g)
def lt(g,h):return le(g,h) and not le(h,g)
@C(None)
def add(g,h):
    if g>h:return add(h,g)
    if g==z:return h
    return F([add(x,h) for x in nodes[g][0]]+[add(g,x) for x in nodes[h][0]], [add(x,h) for x in nodes[g][1]]+[add(g,x) for x in nodes[h][1]])
@C(None)
def G(a,b):
    if a>b:return G(b,a)
    l=[];r=[]
    if a>=3:l.append(G(a-3,b))
    if b>=3:l.append(G(a,b-3))
    if a>=2:
        q=G(a-2,a-2);l.append(q);r.append(q)
    return F(l,r)
@C(None)
def I(k):return z if k==0 else F([I(k-1)]) if k>0 else F([],[I(k+1)])
@C(None)
def opp(g):return F([opp(x) for x in nodes[g][1]],[opp(x) for x in nodes[g][0]])
@C(None)
def c(k):return F([z],[I(-k)])
@C(None)
def L(k,j):return z if j==0 else F([L(k,j-1)],[c(k)])
@C(None)
def mult(x,v):return z if v==0 else add(x,mult(x,v-1)) if v>0 else mult(opp(x),-v)
@C(None)
def G3(a,b,c0):
    h=(a,b,c0); left=[];right=[]
    for i in range(3):
        if h[i]>=3:
            u=list(h);u[i]-=3;left.append(G3(*u))
    if min(h)>=1:right.append(G3(*([min(h)-1]*3)))
    for i in range(2):
        m=min(h[i:i+2])
        if m>=2:
            u=list(h);u[i:i+2]=[m-2]*2;s0=G3(*u);left.append(s0);right.append(s0)
    return F(left,right)
for k in range(1,41):assert eq(G3(6,1,3*k+1),opp(L(k,1))),k
assert eq(add(G(5,10),neg),L(1,1))
print('realization equalities:',41,flush=True)
count=0
for k,l in product(range(1,7),repeat=2):
    if l<=k:continue
    for j in range(1,5):
        for t in range(1,5):
            S=mult(L(l,j),t)
            assert lt(S,L(k,1)),(k,l,j,t);count+=1
print('hierarchy single-level sum checks:',count,flush=True)
count=0
for v in product(range(-2,3),repeat=3):
    S=z
    for k,x in enumerate(v,1):S=add(S,mult(L(k,1),x))
    first=next((x for x in v if x),0)
    assert (eq(S,z) if first==0 else lt(z,S) if first>0 else lt(S,z)),v
    count+=1
print('signed lexicographic checks:',count,flush=True)
