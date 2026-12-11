from functools import lru_cache
from itertools import product
from math import inf
def moves(x,r):
    for w in ((2,3) if r else (1,2)):
        for i in range(len(x)-w+1):
            h=min(x[i:i+w])-(4-w)
            if h>=0: yield w,x[:i]+(h,)*w+x[i+w:]
@lru_cache(None)
def F(x):
    return max((min((int(w==2)+F(z) for w,z in moves(y,False)),default=inf) for _,y in moves(x,True)),default=0)
def main():
    count=0
    for a,c,d in product(range(1,21),repeat=3):
        m=min(a,c,d)
        if (m>=7 and m%4==3 and a==d==m) or (m%4==0 and max(min(a,c),min(c,d))<=m+1):
            assert F((1,a,c,d))==(m+1)//4 if m%4==3 else F((1,a,c,d))==m//4
            count+=1
    for n in range(1,41):
        expected=inf if n%4 in (1,2) or n==3 else (n+1)//4
        assert F((1,n,n,n))==expected
    print(count, "family checks and 40 symmetric checks")
if __name__=="__main__": main()
