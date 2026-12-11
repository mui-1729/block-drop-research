"""Finite checks of the auxiliary families in the width-four mod-four reduction."""
from functools import lru_cache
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
def F(x):
    rm=moves(x,"R")
    return max((
        min((int(l.startswith("S"))+F(z)
             for l,z in moves(y,"L").items()),default=inf)
        for y in rm.values()
    ),default=0)

def left_cost(x):
    return min((int(l.startswith("S"))+F(z)
                for l,z in moves(x,"L").items()),default=inf)

def expected_b(n):
    return 3 if n%4==1 else 2

def expected_c(n):
    return 3 if n%4==0 else 2

def main():
    for n in range(13,101):
        b_families=((4,n-3,n,n),(4,n,n-3,n),(4,n,n,n-3))
        c_families=((4,n-2,n-2,n),(4,n,n-2,n-2))
        for x in b_families:
            assert F(x)==expected_b(n),(n,x,F(x),expected_b(n))
        for x in c_families:
            assert F(x)==expected_c(n),(n,x,F(x),expected_c(n))
        assert left_cost((4,n,n,n))==expected_b(n),(n,left_cost((4,n,n,n)))
    for k in range(14,101):
        x=(4,k,k,k)
        right={r:y for r,y in moves(x,"R").items()}
        for r in ("S2","S3"):
            branch=min((int(l.startswith("S"))+F(z)
                        for l,z in moves(right[r],"L").items()),default=inf)
            assert branch<=2,(k,r,branch)
        assert F(x)==(3 if k%4==2 else 2),(k,F(x))
    print("PASS: auxiliary families n=13..100; A_k branches k=14..100")
    print("cache:",F.cache_info())

if __name__=="__main__":
    main()
