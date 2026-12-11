"""Independent sanity check of the exact positive width-three formula."""
from functools import lru_cache
from itertools import product
from math import inf

def moves(x, right):
    for k in ((2,3) if right else (1,2)):
        for i in range(len(x)-k+1):
            h=min(x[i:i+k])-(4-k)
            if h>=0:
                yield k,x[:i]+(h,)*k+x[i+k:]

@lru_cache(None)
def exact(x):
    return max((min((int(k==2)+exact(z) for k,z in moves(y,False)),
                    default=inf) for _,y in moves(x,True)),default=0)

def formula(x):
    a,c,e=x
    m=min(x)
    if m%4 in (1,2):
        return inf
    if m%4==3:
        return (m+1)//4 if a==e==m else inf
    g=max(min(a,c),min(c,e))-m
    u=(0,0,3,2,1)[g%5]
    return m//4+u if g>=4*u else inf

if __name__=="__main__":
    n=0
    for x in product(range(1,31),repeat=3):
        assert exact(x)==formula(x),x
        n+=1
    print("PASS:",n,"positive width-three vectors")
