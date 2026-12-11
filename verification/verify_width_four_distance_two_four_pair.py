from functools import lru_cache
from itertools import product
from math import inf

def moves(x, right):
    for w,h in (((2,2),(3,1)) if right else ((1,3),(2,2))):
        for i in range(len(x)-w+1):
            k=min(x[i:i+w])-h
            if k>=0:
                yield w,x[:i]+(k,)*w+x[i+w:]

@lru_cache(None)
def cost(x,right):
    if right:
        return max((cost(y,False) for _,y in moves(x,True)),default=0)
    return min((int(w==2)+cost(y,True) for w,y in moves(x,False)),default=inf)

if __name__=="__main__":
    count=0
    for a,b in product(range(4,41),repeat=2):
        for x in ((4,a,4,b),(b,4,a,4)):
            assert cost(x,True)==1,x
            count+=1
    assert cost((4,8,8,4),True)==2
    print(count)
