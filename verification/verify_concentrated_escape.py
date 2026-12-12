"""Exact Conway comparisons for square-free concentrated vertical resources."""
from functools import cache
from fractions import Fraction
from itertools import product
from random import Random

Z=(frozenset(),frozenset())
def form(L,R):return (frozenset(L),frozenset(R))
@cache
def num(x):
    x=Fraction(x)
    if x==0:return Z
    if x.denominator==1:
        return form([num(x-1)],[]) if x>0 else form([],[num(x+1)])
    step=Fraction(1,x.denominator)
    return form([num(x-step)],[num(x+step)])
@cache
def le(a,b):return not any(le(b,c) for c in a[0]) and not any(le(c,a) for c in b[1])
def eq(a,b):return le(a,b) and le(b,a)
@cache
def game(w):
    l=set();r=set()
    for i,h in enumerate(w):
        if h>=3:l.add(game(w[:i]+(h-3,)+w[i+1:]))
    for i in range(len(w)-1):
        m=min(w[i:i+2])
        if m>=2:
            a=game(w[:i]+(m-2,)*2+w[i+2:]);l.add(a);r.add(a)
    for i in range(len(w)-2):
        m=min(w[i:i+3])
        if m:r.add(game(w[:i]+(m-1,)*3+w[i+3:]))
    return form(l,r)
@cache
def ladder(R,k,x):return x if k==0 else form([ladder(R,k-1,x)],[num(R)])
def capacity(n,i):return (i//3)+(n-i-1)//3

def single(n,i,h):
    p=h//3;d=n//3;R=1-d
    if n<3:return num(p)
    if h%3 or capacity(n,i)==d:return num(Fraction(R)-Fraction(1,2**p))
    return ladder(R,p,num(R))

def exitval(n,i,j,h):
    # escape at i, remaining high at j; includes pure right-only other side
    p=h//3;d=n//3;R=1-d;d0=capacity(n,i);delta=d-d0
    if j<i: side=i;local=j
    else: side=n-i-1;local=j-i-1
    if side<3:return num(R+delta-1+p)
    if h%3 or capacity(side,local)==side//3:
        return num(Fraction(R+delta)-Fraction(1,2**p))
    return ladder(R+delta,p,num(R+delta))

def predict(n,i,j,hi,hj):
    p,q=hi//3,hj//3;d=n//3;R=1-d
    ei,ej=hi%3==0,hj%3==0
    if not ei and not ej:return num(Fraction(R)-Fraction(1,2**(p+q)))
    if ei and not ej:return ladder(R,p,exitval(n,i,j,hj))
    if ej and not ei:return ladder(R,q,exitval(n,j,i,hi))
    di,dj=d-capacity(n,i),d-capacity(n,j)
    if not di and not dj:return ladder(R,p+q,num(R))
    if di and not dj:return ladder(R,p,exitval(n,i,j,hj))
    if dj and not di:return ladder(R,q,exitval(n,j,i,hi))
    return form([ladder(R,p-1,exitval(n,i,j,hj)),ladder(R,q-1,exitval(n,j,i,hi))],[num(R)])

def clear():
    game.cache_clear();le.cache_clear();ladder.cache_clear();num.cache_clear()

def filler(n,high,rng):
    w=[1]*n
    for i,h in high.items():w[i]=h
    for i in range(n):
        if i not in high and (i==0 or w[i-1]==1) and (i==n-1 or w[i+1]==1) and rng.randrange(2):w[i]=2
    return tuple(w)

def main():
    c=0
    for n in range(1,11):
        for i,p,r in product(range(n),range(1,5),range(3)):
            h=3*p+r;w=(1,)*i+(h,)+(1,)*(n-i-1)
            assert eq(game(w),single(n,i,h)),('single',w)
            c+=1
        clear()
    print('single high-column exact comparisons:',c,flush=True)
    c=0
    for n in range(3,13):
        for i in range(n-2):
            j=i+2
            if i//3+1+(n-j-1)//3!=n//3:continue
            for p,q,r,s in product(range(1,4),range(1,4),range(3),range(3)):
                hi,hj=3*p+r,3*q+s
                w=(1,)*i+(hi,1,hj)+(1,)*(n-j-1)
                assert eq(game(w),predict(n,i,j,hi,hj)),('double',w)
                c+=1
            clear()
        print('two-column through width',n,':',c,flush=True)
    print('two-column exact comparisons:',c,flush=True)
    rng=Random(946)
    c=0
    for _ in range(180):
        n=rng.randint(3,16);i=rng.randrange(n-2);j=i+2
        if i//3+1+(n-j-1)//3!=n//3:continue
        hi,hj=rng.randint(3,14),rng.randint(3,14)
        w=filler(n,{i:hi,j:hj},rng)
        assert eq(game(w),predict(n,i,j,hi,hj)),('random',w)
        c+=1;clear()
    print('random isolated low filler comparisons:',c,flush=True)
if __name__=='__main__':main()
