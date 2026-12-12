"""Independent short-game comparison and direct normal-play verification."""
from functools import cache
from itertools import product
from random import Random

@cache
def moves(x,p):
    out=set()
    for i in range(len(x)-1):
        if x[i]==x[i+1]==2:
            out.add(x[:i]+(0,0)+x[i+2:])
    if p==1:
        for i in range(len(x)-2):
            m=min(x[i:i+3])
            if m: out.add(x[:i]+(m-1,)*3+x[i+3:])
    return out
@cache
def G(x):
    return tuple(frozenset(G(y) for y in moves(x,p)) for p in (0,1))
@cache
def le(a,b):
    return not any(le(b,c) for c in a[0]) and not any(le(c,a) for c in b[1])
def eq(a,b): return le(a,b) and le(b,a)
Z=(frozenset(),frozenset())
@cache
def num(n):
    if not n:return Z
    if n>0:return (frozenset([num(n-1)]),frozenset())
    return (frozenset(),frozenset([num(n+1)]))
@cache
def add(a,b):
    return tuple(frozenset([add(x,b) for x in a[p]]+[add(a,x) for x in b[p]]) for p in (0,1))
star=(frozenset([Z]),frozenset([Z]))
def switch(l,r): return (frozenset([num(l)]),frozenset([num(r)]))
X=switch(0,-1); Y=switch(0,-2)

def label(a,k,b):
    q=a//3+b//3; i,j=a%3,b%3
    if k==2:return (q,'X' if i==j==2 else 's')
    if k==3:
        if i==j==2:return (q+1,'X')
        return (q,'Y' if i+j==3 else 'X')
    raise ValueError(k)

def predict(labels):
    q=sum(q for q,t in labels);s=sum(t=='s' for q,t in labels)%2
    x=sum(t=='X' for q,t in labels);y=sum(t=='Y' for q,t in labels)
    q+=x//2+2*(y//2);x%=2;y%=2
    if q or x+y+s>=2:return 'R'
    return 'N' if x+y+s==1 else 'P'
@cache
def win(x,p):return any(not win(y,1-p) for y in moves(x,p))
def outcome(x):return {(True,True):'N',(False,False):'P',(True,False):'L',(False,True):'R'}[win(x,0),win(x,1)]

def main():
    ct=cb=0
    for n in range(9):
        for w in product((1,2),repeat=n):
            assert eq(G((1,1,1)+w),add(G(w),num(-1))),w
            assert eq(G(w+(1,1,1)),add(G(w),num(-1))),w
            ct+=2
            for c in (1,2):
                assert le(add(G(w),num(-1)),G((c,)+w)),(c,w)
                cb+=1
    print('terminal triple identities:',ct,'one-cell lower bounds:',cb,flush=True)
    c=0
    for a,b,k in product(range(9),range(9),(2,3)):
        q,t=label(a,k,b)
        assert eq(G((1,)*a+(2,)*k+(1,)*b),add(num(-q),{'s':star,'X':X,'Y':Y}[t])),(a,k,b)
        c+=1
    assert eq(add(X,X),num(-1));assert eq(add(Y,Y),num(-2))
    print('single-run exact values:',c,'switch cancellation: 2',flush=True)
    rng=Random(1729)
    cases=0
    for _ in range(1500):
        x=();labels=[]
        for _ in range(rng.randint(1,4)):
            k=rng.choice((0,2,3))
            a=rng.randrange(4);b=rng.randrange(4)
            if k==0:
                w=(1,)*(a+b);labels.append(((a+b)//3,'0'))
            else:
                w=(1,)*a+(2,)*k+(1,)*b;labels.append(label(a,k,b))
            x+=w+(0,)
        assert outcome(x)==predict(labels),(x,labels,outcome(x),predict(labels))
        cases+=1
        win.cache_clear(); moves.cache_clear()
    print('independent sums (both starting players):',cases,flush=True)
if __name__=='__main__': main()
