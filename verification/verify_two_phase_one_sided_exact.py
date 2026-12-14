"""Reproduce r=0,1 exact one-sided Conway-value checks.
Python 3.10+. The two formula checks were originally run separately.
The consolidated script below uses the same move generator and comparison.
"""
from functools import lru_cache
from itertools import product
import random

games=[]
ids={}
def game(l=(),r=()):
    key=tuple(sorted(set(l))),tuple(sorted(set(r)))
    if key not in ids:
        ids[key]=len(games)
        games.append(key)
    return ids[key]
zero=game()
@lru_cache(None)
def ge(a,b):
    return not any(ge(b,x) for x in games[a][1]) and not any(ge(x,a) for x in games[b][0])
@lru_cache(None)
def neg(a):
    return game([neg(x) for x in games[a][1]],[neg(x) for x in games[a][0]])
@lru_cache(None)
def integer(n):
    return game([integer(n-1)]) if n else zero
@lru_cache(None)
def threshold(a):
    n=0
    while ge(a,integer(n)):
        n+=1
    return n
def moves(b):
    n=len(b)
    for w in (1,2,3):
        h=4-w
        for i in range(n-w+1):
            t=max(x.bit_length() for x in b[i:i+w])
            if t+h<=n:
                a=((1<<h)-1)<<t
                y=list(b)
                for j in range(i,i+w):
                    y[j]|=a
                yield w,tuple(y)
def event(b):
    n=len(b)
    dels=[0]*n
    for i,x in enumerate(b):
        for j in range(n-3):
            if x&(15<<j)==15<<j:
                dels[i]|=15<<j
    for i in range(n-3):
        a=b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4):
            dels[j]|=a
    if not any(dels):
        return None
    return tuple((1<<((a&~d).bit_count()))-1 for a,d in zip(b,dels))
def exit_value(c,r):
    # c is after first event, r is remaining budget.
    while r and (d:=event(c)) is not None:
        c=d
        r-=1
    return value(c,r)
@lru_cache(None)
def value(b,r):
    l=[]
    rr=[]
    for w,y in moves(b):
        c=event(y) if r else None
        v=exit_value(c,r-1) if c is not None else value(y,r)
        if w!=3:l.append(v)
        if w!=1:rr.append(v)
    return game(l,rr)
def left_formula(b,r):
    j=[i for i,a in enumerate(b) if a.bit_length()+3<=len(b)]
    best=0
    for bits in range(1<<len(j)):
        y=list(b)
        for z,i in enumerate(j):
            if bits>>z&1:y[i]|=7<<b[i].bit_length()
        if r and event(y) is not None:continue
        k=bits.bit_count()
        best=max(best,k)
        if r:
            for z,i in enumerate(j):
                if bits>>z&1:continue
                x=y.copy()
                x[i]|=7<<b[i].bit_length()
                c=event(x)
                if c is not None:
                    best=max(best,k+threshold(exit_value(c,r-1)))
    return integer(best)
def right_formula(b,r):
    vals=[0]
    for w,y in moves(b):
        assert w==3
        c=event(y) if r else None
        vals.append(1 if c is None else threshold(neg(exit_value(c,r-1))))
    return neg(integer(max(vals)))
def equal(a,b):
    return ge(a,b) and ge(b,a)
def main():
    random.seed(1729)
    for n in (4,5):
        src=product(range(1<<n),repeat=n) if n==4 else (tuple(random.randrange(1<<n) for _ in range(n)) for _ in range(30000))
        counts=[0,0]
        for b in src:
            if event(b) is not None:continue
            kinds={w for w,_ in moves(b)}
            for side,legal,formula in [(0,{1},left_formula),(1,{3},right_formula)]:
                if not kinds<=legal:continue
                counts[side]+=1
                for r in (0,1):
                    assert equal(value(b,r),formula(b,r)),(b,r,side)
        print(n,counts,"comparisons",sum(counts)*2)
    b=(0,12,4,0)
    assert equal(value(b,0),integer(2))
    assert equal(value(b,1),integer(1))
if __name__=="__main__":
    main()
