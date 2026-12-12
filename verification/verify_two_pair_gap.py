"""Check exact two-pair strip formulas against raw Conway comparisons."""
from verify_low_strip_tail import G, eq, num, add, star, X, Y, Z, predict, outcome, win, moves
from itertools import product
from random import Random

def formula(a,g,b):
    q=a//3+b//3; a%=3;b%=3
    t=(a==2)+(b==2)
    if g==1:
        return add(num(-q),(frozenset([star]),frozenset([num(-t)])))
    q+=g//3
    if g%3!=2 or t==0:return num(-q)
    if t==2:return num(-q-1)
    return add(num(-q),add(X,star))

def labels(a,g,b):
    q=a//3+b//3+g//3;t=(a%3==2)+(b%3==2)
    if g%3!=2 or t==0:return [(q,'0')]
    if t==2:return [(q+1,'0')]
    return [(q,'X'),(0,'s')]

def main():
    c=0
    for a,g,b in product(range(7),range(1,10),range(7)):
        w=(1,)*a+(2,2)+(1,)*g+(2,2)+(1,)*b
        assert eq(G(w),formula(a,g,b)),(a,g,b)
        c+=1
    print('exact two-pair strip values:',c,flush=True)
    rng=Random(1729)
    for _ in range(500):
        w=();ls=[]
        for j in range(rng.randint(1,3)):
            a,b=rng.randrange(4),rng.randrange(4);g=rng.randrange(2,7)
            w+=(1,)*a+(2,2)+(1,)*g+(2,2)+(1,)*b+(0,)
            ls+=labels(a,g,b)
        assert outcome(w)==predict(ls),(w,ls)
        win.cache_clear();moves.cache_clear()
    print('two-pair independent sums (both starting players): 500',flush=True)
if __name__=='__main__': main()
