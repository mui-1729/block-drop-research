from functools import lru_cache
from math import inf
def moves(x, right):
    for w in ((2,3) if right else (1,2)):
        for i in range(len(x)-w+1):
            h=min(x[i:i+w])-4+w
            if h>=0: yield w,x[:i]+(h,)*w+x[i+w:]
@lru_cache(None)
def F(x):
    return max((G(y) for _,y in moves(x,True)),default=0)
def G(x):
    return min((int(w==2)+F(y) for w,y in moves(x,False)),default=inf)
if __name__=="__main__":
    count=0
    for n in range(6,101):
        x=(4,n,n,n)
        if n%4==2:
            assert G(x)>=2
            count+=1
        if n>=9 and n%4==1:
            assert G(x)>=3
            count+=1
        if n>=10 and n%4==2:
            assert F(x)>=3
            count+=1
    print(count)
