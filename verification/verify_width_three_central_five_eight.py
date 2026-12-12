from functools import lru_cache as C
from fractions import Fraction
from collections import Counter
import sys
sys.setrecursionlimit(10000)
N=[]
@C(None)
def node(l,r):
    i=len(N);N.append((l,r));return i
def F(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=F();s=F([z],[z]);minus=F([],[z]);one=F([z]);hot=F([z],[minus])
@C(None)
def num(x):
    x=Fraction(x)
    if not x:return z
    if x.denominator==1:return F([num(x-1)]) if x>0 else F([],[num(x+1)])
    d=Fraction(1,x.denominator);return F([num(x-d)],[num(x+d)])
@C(None)
def le(g,h):return not any(le(h,x) for x in N[g][0]) and not any(le(x,g) for x in N[h][1])
def eq(g,h):return le(g,h) and le(h,g)
def lt(g,h):return le(g,h) and not le(h,g)
def rel(g,h):return '=' if eq(g,h) else '<' if lt(g,h) else '>' if lt(h,g) else '?'
@C(None)
def G(x):
    if x[::-1]<x:return G(x[::-1])
    l=[];r=[]
    for i,a in enumerate(x):
        if a>=3:
            y=list(x);y[i]-=3;l.append(G(tuple(y)))
    for k in (2,3):
        for i in range(len(x)-k+1):
            m=min(x[i:i+k]);d=4-k
            if m>=d:
                y=x[:i]+(m-d,)*k+x[i+k:];g=G(y);r.append(g)
                if k==2:l.append(g)
    return F(l,r)
def sign_rel(g,x):return rel(g,num(x))
def expected(a,b,c,x):
    if b==5:
        if a%3==c%3==2:
            d=Fraction(-1,2**(1+(a-5)//3+(c-5)//3))
            return '=' if x==d else '<' if d<x else '>'
        if x<0:return '>'
        if a==7 or c==7:
            u=c if a==7 else a
            q=min(2,max(0,(u-4)//3))
            return '?' if x<=q else '<'
        return '<'
    if b==6:
        q=int(max(a,c)>=7)
        return '>' if x<Fraction(-1,2) else '<' if x>q else '?'
    if b==7:
        ds=[Fraction(-1,2**((u-2)//3)) for u in (a,c) if u%3==2]
        low=min(ds,default=Fraction(0))
        if x<low or (a==c==7 and x==0):return '>'
        return '<' if x>2 else '?'
    if b==8:
        t=(a-8)//3+(c-8)//3
        q=min(t,1)
        return '>' if x<q or (x==q and t>=2) else '=' if x==q else '<'
    raise ValueError(b)
def verify():
    stats=Counter();positions=Counter()
    for b in range(5,9):
        for a in range(b,36):
            for c in range(a,51):
                g=G((a,b,c));positions[b]+=1
                xs={Fraction(i,2) for i in range(-4,9)}
                for q in (-1,0,1,2):
                    for j in (2,5,9):xs.update((Fraction(q)+Fraction(1,2**j),Fraction(q)-Fraction(1,2**j)))
                if b==5 and a%3==c%3==2:
                    d=Fraction(-1,2**(1+(a-5)//3+(c-5)//3));xs.update((d,2*d,d/2))
                if b==7:
                    for u in (a,c):
                        if u%3==2:
                            d=Fraction(-1,2**((u-2)//3));xs.update((d,2*d,d/2))
                for x in xs:
                    got=sign_rel(g,x);ex=expected(a,b,c,x)
                    assert got==ex,(a,b,c,x,got,ex)
                    stats[b]+=1
        print('central',b,'positions',positions[b],'numeric comparisons',stats[b],flush=True)
    for c in range(4,101):
        g=G((4,5,c));q=min(2,max(0,(c-4)//3));positive=c>=13
        assert (lt(num(q),g) if positive else eq(num(q),g)),c
        for j in range(10):assert lt(g,num(Fraction(q)+Fraction(1,2**j))),(c,j)
    print('boundary (4,5,c) center/upper checks:',97*11,flush=True)
    print('total main positions:',sum(positions.values()),'numeric comparisons:',sum(stats.values()),'boundary checks:',97*11,'nodes:',len(N),flush=True)
if __name__=='__main__':verify()
