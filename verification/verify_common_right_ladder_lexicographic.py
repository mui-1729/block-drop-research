from functools import lru_cache as C
from itertools import combinations_with_replacement
nodes=[]
@C(None)
def node(l,r):
    i=len(nodes);nodes.append((l,r));return i
def F(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=F();s=F([z],[z]);neg=F([],[z])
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
def L(q,j):return z if j==0 else F([L(q,j-1)],[q])
@C(None)
def total(q,t):return z if not t else add(L(q,t[0]),total(q,t[1:]))
seq=[()]+[t for size in range(1,4) for t in combinations_with_replacement(range(1,4),size)]
for name,q in [('c',F([z],[neg])),('b',F([z],[add(s,neg)]))]:
    count=0
    for i,x in enumerate(seq):
        for y in seq[i:]:
            a,b=total(q,x),total(q,y)
            assert (eq(a,b) if x==y else lt(a,b)),(name,x,y);count+=1
    print(name,'comparisons:',count,flush=True)
