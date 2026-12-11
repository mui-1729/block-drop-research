"""Check the structural r=0 evaluator against independent minimax."""
from itertools import product
from functools import lru_cache

def moves(x, t):
    for k, d in ((1,3),(2,2)) if t == 0 else ((3,1),(2,2)):
        for i in range(len(x)-k+1):
            m = min(x[i:i+k])
            if m >= d:
                yield x[:i] + (m-d,)*k + x[i+k:]

@lru_cache(None)
def win(x, t):
    return any(not win(y, 1-t) for y in moves(x,t))

# 0,s,B,F,A
T = ((0,1,2,3,4),(1,0,3,2,4),(2,3,4,4,4),
     (3,2,4,4,4),(4,4,4,4,4))

def runs(x):
    z = []
    for a in x+(0,):
        if a:
            z.append(a)
        elif z:
            yield tuple(z)
            z = []

def q(x):
    r = list(runs(x))
    if all(len(y)<=2 for y in r):
        v=0
        for y in r:
            a,b=sorted((0,)+y if len(y)==1 else y)
            w = (0 if b<=2 else 4) if a<=1 else (1 if b<=4 else 3) if a==2 else 3 if a==3 else 2 if a==4 else 0
            v=T[v][w]
        return v in (0,2,4)
    if any(len(y)==3 for y in r):
        a,b,c=next(y for y in r if len(y)==3)
        m=min(a,b,c)
        reserve=any(len(y)==1 and y[0]>=3 for y in r)
        if reserve:
            return m>=3 or (m==1 and not ((a==1 and min(b,c)==3) or (c==1 and min(a,b)==3)))
        return (a==c==3 and b>=3) or m==4
    a,b,c,d=next(y for y in r if len(y)==4)
    m=min(a,b,c,d)
    if m>=4: return True
    if m in (2,3): return False
    if a==1: return min(b,c,d)==4
    if d==1: return min(a,b,c)==4
    if b==1: return a>=3 and d>=3 and min(c,d)!=3
    return a>=3 and d>=3 and min(a,b)!=3

def check(n,h,split=False):
    count=0
    for x in product(range(h+1),repeat=n):
        if split and 0 not in x: continue
        assert q(x)==(not win(x,1)), (x,1)
        assert any(q(y) for y in moves(x,0))==win(x,0), (x,0)
        count+=1
    print(n,h,split,count,2*count,'zero mismatches')

if __name__=='__main__':
    check(4,4)
    check(4,5)
    check(5,5,True)
