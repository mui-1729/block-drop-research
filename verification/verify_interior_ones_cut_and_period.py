from functools import lru_cache as cache
from itertools import product
N=[];D={}
def node(l=(),r=()):
    k=tuple(sorted(set(l))),tuple(sorted(set(r)))
    if k not in D:D[k]=len(N);N.append(k)
    return D[k]
z=node();m=node((),(z,));one=node((z,),())
@cache(None)
def ge(x,y):return x==y or (not any(ge(y,r) for r in N[x][1]) and not any(ge(l,x) for l in N[y][0]))
@cache(None)
def add(x,y):
    if x==z:return y
    if y==z:return x
    a,b=N[x];c,d=N[y]
    return node([add(l,y) for l in a]+[add(x,l) for l in c],[add(r,y) for r in b]+[add(x,r) for r in d])
@cache(None)
def g(x):
    if 0 in x:
        i=x.index(0);return add(g(x[:i]),g(x[i+1:]))
    if x>x[::-1]:return g(x[::-1])
    l=[];r=[]
    for i,v in enumerate(x):
        if v>=3:l.append(g(x[:i]+(v-3,)+x[i+1:]))
    for i in range(len(x)-1):
        v=min(x[i:i+2])
        if v>=2:
            q=g(x[:i]+(v-2,)*2+x[i+2:]);l.append(q);r.append(q)
    for i in range(len(x)-2):
        v=min(x[i:i+3])
        if v:r.append(g(x[:i]+(v-1,)*3+x[i+3:]))
    return node(l,r)
def eq(x,y):return ge(x,y) and ge(y,x)
AB=[a for n in range(1,3) for a in product(range(2,5),repeat=n)]
count=0
for a in AB:
    for b in AB:
        for k in range(2,5):
            for l in range(2,5):
                C=a+(1,)*k;E=(1,)*l+b
                joined=g(C+E);split=add(g(C),g(E))
                assert ge(split,joined) and ge(add(joined,one),split),(a,b,k,l)
                count+=1
print('cut bounds:',count,flush=True)
count=0
for a in AB:
    for b in AB:
        s0=max(9,3*((sum(a)+sum(b))//3+1))
        for s in range(s0,s0+3):
            u=g(a+(1,)*s+b);w=g(a+(1,)*(s+3)+b)
            assert eq(w,add(u,m)),(a,b,s)
            count+=1
print('period:',count,flush=True)
for s in (2,3):
    u=g((3,)+(1,)*s+(6,));w=g((3,)+(1,)*(s+3)+(6,))
    assert ge(add(u,m),w) and not ge(w,add(u,m))
print('strict counterexamples: 2; game nodes:',len(N))
