from functools import lru_cache
from math import inf

def moves(x, right):
    for w,h in ([(2,2),(3,1)] if right else [(1,3),(2,2)]):
        for i in range(5-w):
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
    for a in range(4,41):
        for b in range(4,41):
            v=cost((4,a,b,4),True)
            assert 1<=v<=2
            if min(a,b)<8 or min(a,b)%5!=3:
                assert v==1
            count+=1
    print(count)
