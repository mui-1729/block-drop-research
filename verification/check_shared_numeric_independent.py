from functools import cache
from fractions import Fraction as F
from collections import Counter
from shared_numeric import solve,S
import sys

def E(L,R):
    l=max((p[0] for p in L),default=None); u=min((p[2] for p in R),default=None)
    a=any(p[0]==l and p[1] for p in L);b=any(p[2]==u and p[3] for p in R)
    if l is not None and u is not None and (l>u or l==u and (a or b)):
        return u,not b,l,not a
    scale=1
    while True:
        lo=None if l is None else (l*scale).__floor__()+1 if a else (l*scale).__ceil__()
        hi=None if u is None else (u*scale).__ceil__()-1 if b else (u*scale).__floor__()
        if lo is None or hi is None or lo<=hi:
            q=F(lo if lo is not None and lo>0 else hi if hi is not None and hi<0 else 0,scale)
            return q,True,q,True
        scale*=2

def check(n):
    layers,stable=solve(n,30,3)
    def toboard(w):return sum(1<<(r*n+i) for i,c in enumerate(w) for r in range(n) if c>>r&1)
    def cells(b):return {(i,r) for r in range(n) for i in range(n) if b>>(r*n+i)&1}
    def bits(c):return sum(1<<(r*n+i) for i,r in c)
    def compact(c):return bits({(i,r) for i in range(n) for r in range(sum(x==i for x,y in c))})
    @cache
    def reflect(b):return bits({(n-1-i,r) for i,r in cells(b)})
    def canon(b):return min(b,reflect(b))
    @cache
    def options(b,r,p):
        c=cells(b);out=set()
        for w,h in (((1,3),(2,2)) if p==0 else ((3,1),(2,2))):
            for i in range(n-w+1):
                shape={(x,y) for x in range(i,i+w) for y in range(h)}
                def shifted(y):return {(x,t+y) for x,t in shape}
                y=n-h
                if shifted(y)&c:continue
                while y>0 and not shifted(y-1)&c:y-=1
                d=c|shifted(y);rr=r
                while rr:
                    delete=set()
                    for x,z in d:
                        for dx,dz in ((1,0),(0,1)):
                            line={(x+k*dx,z+k*dz) for k in range(4)}
                            if line<=d:delete|=line
                    if not delete:break
                    d=cells(compact(d-delete));rr-=1
                out.add((canon(bits(d)),rr))
        return tuple(out)
    @cache
    def profile(b,r,m):
        prior=[profile(b,r,j) for j in range(m)]
        return E(*([profile(c,rr,m) for c,rr in options(b,r,p)]+prior for p in (0,1)))
    total=0
    for r,layer in enumerate(layers):
        for i,w in enumerate(stable):
            for m in range(4):
                a,b,c,d=layer[4*i+m];pred=(F(a,S),b,F(c,S),d)
                got=profile(canon(toboard(w)),r,m)
                assert pred==got,(n,r,w,m,pred,got)
                total+=1
    print('independent fraction/cell-board layer comparisons',n,total,flush=True)
    @cache
    def number_options(x,p):
        if x.denominator==1:
            return (x-1,) if p==0 and x>0 else (x+1,) if p==1 and x<0 else ()
        return (x+F(-1 if p==0 else 1,x.denominator),)
    @cache
    def win(b,r,m,x,p):
        return (any(not win(c,rr,m,x,1-p) for c,rr in options(b,r,p)) or
                any(not win(b,r,j,x,1-p) for j in range(m)) or
                any(not win(b,r,m,y,1-p) for y in number_options(x,p)))
    from random import Random
    rng=Random(n);count=0
    for _ in range(100):
        i=rng.randrange(len(stable));r=rng.randrange(0,min(4,len(layers)));m=rng.randrange(4)
        a,lc,b,uc=profile(canon(toboard(stable[i])),r,m)
        for q in {a,b,a-F(1,2),b+F(1,2),(a+b)/2}:
            exp=(not(q>b or q==b and uc),q<a or q==a and lc)
            board=canon(toboard(stable[i])); got=(win(board,r,m,-q,0),not win(board,r,m,-q,1))
            assert exp==got,(n,i,r,m,q,exp,got)
            count+=1
    print('direct two-start normal-play dyadic comparisons',n,count,flush=True)
    print('tail stable type multiplicities',Counter(layers[-1]),flush=True)
    print('zero phase and all-r empty profiles m0..3:')
    i=stable.index((0,)*n)
    for r,layer in enumerate(layers):print(r,[(str(F(a,S)),b,str(F(c,S)),d) for a,b,c,d in layer[4*i:4*i+4]])
if __name__=='__main__':check(int(sys.argv[1]))
