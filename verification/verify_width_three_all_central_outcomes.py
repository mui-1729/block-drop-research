from functools import lru_cache
from math import inf
from collections import Counter
def moves(x,left):
    if left:
        for i,a in enumerate(x):
            if a>=3:yield x[:i]+(a-3,)+x[i+1:],0
    for i in range(2):
        m=min(x[i:i+2])
        if m>=2:yield x[:i]+(m-2,)*2+x[i+2:],int(left)
    if not left and min(x)>=1:yield (min(x)-1,)*3,0
@lru_cache(None)
def cost(x,left):
    if x[::-1]<x:return cost(x[::-1],left)
    a=[cost(y,not left)+d for y,d in moves(x,left)]
    return min(a,default=inf) if left else max(a,default=0)
def right_formula(x):
    a,b,c=x;m=min(x)
    if not m:
        return not any(min(x[i:i+2]) in (2,3,7) for i in range(2))
    if m%4 in (1,2):return False
    if m%4==3:return a==c==m
    g=max(min(a,b),min(b,c))-m
    return g not in (2,3,7)
def right_cost_positive(x):
    a,b,c=x;m=min(x);k,r=divmod(m,4)
    if r in (1,2):return inf
    if r==3:return k+1 if a==c==m else inf
    g=max(min(a,b),min(b,c))-m
    return inf if g in (2,3,7) else k+(0,0,3,2,1)[g%5]
def central_cost(a,b,c):
    k,r=divmod(b,4)
    if r==0:return (k if max(a,c)>=b+3 else inf,k)
    if r==1:return (k if b+2 in (a,c) else inf,inf)
    if r==2:return k+1,inf
    return k,k+1 if a==c==b else inf
n=0;stats=Counter();n_cost=0;n_central=0
for a in range(1,41):
    for b in range(1,41):
        for c in range(a,41):
            x=(a,b,c);l=cost(x,True);r=cost(x,False)
            rf=right_formula(x);lf=any(right_formula(y) for y,_ in moves(x,True))
            assert (l<inf)==lf and (r<inf)==rf,(x,l,r,lf,rf)
            n+=1
            if min(x)>=4:
                assert r==right_cost_positive(x),(x,r,right_cost_positive(x))
                assert l==min((d+right_cost_positive(y) for y,d in moves(x,True)),default=inf),(x,l)
                n_cost+=1
            if b>=4 and a>=b and c>=b:
                assert (l,r)==central_cost(a,b,c),(x,l,r,central_cost(a,b,c))
                n_central+=1;stats[b%4]+=1
print('all positive triples (reflection reduced):',n)
print('two-hand outcome checks:',2*n)
print('minimum>=4 two-hand S-cost checks:',2*n_cost)
print('central minimum>=4 two-hand closed-form cost checks:',2*n_central,'positions:',n_central,'by residue:',dict(sorted(stats.items())))
print('all assertions passed; recursive cache:',cost.cache_info())
