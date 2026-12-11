"""Finite sanity checks for exact width-four minimum-two and minimum-three theorems."""
from functools import lru_cache
from itertools import product
from math import inf

def moves(x, side):
    specs=(("S",2),("H",3)) if side=="R" else (("V",1),("S",2))
    out={}
    for name,k in specs:
        for i in range(len(x)-k+1):
            h=min(x[i:i+k])-(4-k)
            if h>=0:
                out[name+str(i+1)]=x[:i]+(h,)*k+x[i+k:]
    return out

@lru_cache(None)
def exact_cost(x):
    rm=moves(x,"R")
    return max((
        min((int(l.startswith("S"))+exact_cost(z)
             for l,z in moves(y,"L").items()),default=inf)
        for y in rm.values()
    ),default=0)

def expected_minimum_three(x):
    a,b,c,d=x
    return 1 if b==c==3 and max(a,d)>=6 else inf

def main():
    n2=n3=0
    for x in product(range(1,21),repeat=4):
        if min(x)==2:
            assert exact_cost(x)==inf,(x,exact_cost(x))
            n2+=1
        elif min(x)==3:
            assert exact_cost(x)==expected_minimum_three(x),(x,exact_cost(x),expected_minimum_three(x))
            n3+=1
    assert (n2,n3)==(25345,21455)
    print("PASS: minimum 2:",n2,"vectors; minimum 3:",n3,"vectors")
    print("cache:",exact_cost.cache_info())

if __name__=="__main__":
    main()
