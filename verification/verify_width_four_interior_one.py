"""Finite sanity checks for width-four states with an interior height-one column."""
from functools import lru_cache
from itertools import product
from math import inf

def moves(x, side):
    specs=(("S",2),("H",3)) if side=="R" else (("V",1),("S",2))
    out={}
    for name,w in specs:
        for i in range(len(x)-w+1):
            h=min(x[i:i+w])-(4-w)
            if h>=0:
                out[name+str(i+1)]=x[:i]+(h,)*w+x[i+w:]
    return out

@lru_cache(None)
def fr(x):
    rm=moves(x,"R")
    return max((
        min((int(l.startswith("S"))+fr(z)
             for l,z in moves(y,"L").items()),default=inf)
        for y in rm.values()
    ),default=0)

@lru_cache(None)
def fl(x):
    return min((int(l.startswith("S"))+fr(z)
                for l,z in moves(x,"L").items()),default=inf)

def lam(a,h):
    if h==0:
        return 0
    if h==1:
        return inf
    if h==2:
        return 1
    if a>=6:
        return 0
    return (2 if h%5==1 else 1 if h%5==2 else 0)

def formula(x):
    ones=[i for i,v in enumerate(x) if v==1]
    if len(ones)>=2:
        if x[1]==x[2]==1 and x[0]>=3 and x[3]>=3:
            return 0
        return inf
    if len(ones)!=1:
        return None
    i=ones[0]
    a,b,c,d=x
    if i==1:
        if a<=2 or d<=2:
            return inf
        return lam(a,min(c,d)-2)
    if i==2:
        if a<=2 or d<=2:
            return inf
        return lam(d,min(a,b)-2)
    return None

def main():
    interior_checked=0
    for x in product(range(1,21),repeat=4):
        if min(x)!=1:
            continue
        want=formula(x)
        if want is None:
            continue
        assert fr(x)==want,(x,fr(x),want)
        interior_checked+=1
    lambda_checked=0
    for a in range(3,21):
        for h in range(0,101):
            assert fl((a,1,h,h))==lam(a,h),(a,h,fl((a,1,h,h)),lam(a,h))
            lambda_checked+=1
    assert interior_checked==15961
    assert lambda_checked==1818
    print("PASS: interior-one states:",interior_checked)
    print("PASS: bridge lemma states:",lambda_checked)
    print("cache:",fr.cache_info(),fl.cache_info())

if __name__=="__main__":
    main()
