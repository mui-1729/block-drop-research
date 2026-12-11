from functools import lru_cache as C
from itertools import combinations_with_replacement
from collections import Counter
import sys
sys.setrecursionlimit(20000)
nodes=[]
@C(None)
def node(l,r):
    i=len(nodes);nodes.append((l,r));return i
def F(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=F();star=F([z],[z]);minus=F([],[z]);half=F([minus],[z]);minus2=F([],[minus])
@C(None)
def add(g,h):
    if g>h:return add(h,g)
    if g==z:return h
    return F([add(x,h) for x in nodes[g][0]]+[add(g,x) for x in nodes[h][0]], [add(x,h) for x in nodes[g][1]]+[add(g,x) for x in nodes[h][1]])
@C(None)
def le(g,h):return not any(le(h,x) for x in nodes[g][0]) and not any(le(x,g) for x in nodes[h][1])
def rel(a,b):return '=' if le(a,b) and le(b,a) else '<' if le(a,b) else '>' if le(b,a) else '?'
# levels are ordered by positive t: 1/2, 1, 2.
v=(half,minus,minus2)
@C(None)
def c(t,b):return F([z],[add(v[t],star) if b else v[t]])
@C(None)
def L(t,b,j):return z if not j else F([L(t,b,j-1)],[c(t,b)])
@C(None)
def total(ts):return z if not ts else add(L(*ts[0]),total(ts[1:]))
def key(ts,t,b):
    a=tuple(j for i,k,j in ts if (i,k)==(t,b));return (len(a),a)
def pred(a,b):
    for t in range(3):
        x=[key(a,t,i) for i in range(2)];y=[key(b,t,i) for i in range(2)]
        if x!=y:return '<' if all(p<=q for p,q in zip(x,y)) else '>' if all(p>=q for p,q in zip(x,y)) else '?'
    return '='
for levels,J,K in [((1,2),2,3),((0,1,2),2,2)]:
    ts=[t for k in range(K+1) for t in combinations_with_replacement([(i,b,j) for i in levels for b in (0,1) for j in range(1,J+1)],k)]
    count=0;star_count=0;stats=Counter()
    for i,a in enumerate(ts):
        for b in ts[i:]:
            g,h=total(a),total(b)
            got=rel(g,h);expected=pred(a,b);assert got==expected,(a,b,got,expected)
            assert rel(g,add(h,star))=='?',(a,b)
            count+=1;star_count+=1;stats[got]+=1
    print(f'levels={levels}: sums={len(ts)}, comparisons={count}, star={star_count}, results={dict(stats)}',flush=True)
# Projection lemma: at level t, opposite color a larger in X than Y implies c(t,b)+Y<=X.
count=0
for t in (0,1,2):
    ts=[u for k in range(3) for u in combinations_with_replacement([(i,b,j) for i in range(t,3) for b in (0,1) for j in (1,2)],k)]
    for x in ts:
        for y in ts:
            for a in (0,1):
                if key(x,t,a)>key(y,t,a):
                    assert le(add(c(t,1-a),total(y)),total(x)),(t,x,y,a)
                    count+=1
print('projection lemma checks:',count,flush=True)
print('all assertions passed')
