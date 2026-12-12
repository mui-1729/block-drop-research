"""Direct checks for the five-element outcome quotient of covered low strips."""
from verify_low_strip_tail import G, num, add, star, X, Y, Z, label, outcome, win, moves, le
from verify_two_pair_gap import formula
from random import Random
from itertools import product

names=('0','s','B','F','A')
table=(('0','s','B','F','A'),('s','0','F','B','A'),('B','F','A','A','A'),('F','B','A','A','A'),('A','A','A','A','A'))
def op(a,b):return table[names.index(a)][names.index(b)]
result={'0':'P','s':'N','B':'R','F':'N','A':'R'}
def value_outcome(g):
    p=le(Z,g);q=le(g,Z)
    return 'P' if p and q else 'L' if p else 'R' if q else 'N'
def one(a,k,b):
    q,t=label(a,k,b)
    return 'A' if q else 's' if t=='s' else 'F'
def two(a,g,b):
    q=a//3+b//3
    if g==1:return 'A' if q else 'B'
    q+=g//3;t=(a%3==2)+(b%3==2)
    if q:return 'A'
    if g%3!=2 or not t:return '0'
    return 'A' if t==2 else 'B'

def main():
    D=[(frozenset([star]),frozenset([num(-i)])) for i in range(3)]
    atoms=[(Z,'0'),(star,'s'),(X,'F'),(Y,'F'),(num(-1),'A')]+[(d,'B') for d in D]
    c=0
    for n in range(5):
        for xs in product(atoms,repeat=n):
            g=Z;v='0'
            for h,t in xs:g=add(g,h);v=op(v,t)
            assert value_outcome(g)==result[v]
            assert value_outcome(add(g,star))==result[op(v,'s')]
            c+=2
    print('abstract sums and star contexts:',c,flush=True)
    rng=Random(1729)
    for _ in range(1000):
        w=();v='0'
        for j in range(rng.randint(1,4)):
            a,b=rng.randrange(3),rng.randrange(3);k=rng.randrange(4)
            if k==0:
                z=(1,)*(a+b);t='A' if a+b>=3 else '0'
            elif k==1:
                g=rng.randrange(1,5);z=(1,)*a+(2,2)+(1,)*g+(2,2)+(1,)*b;t=two(a,g,b)
            else:
                z=(1,)*a+(2,)*k+(1,)*b;t=one(a,k,b)
            w+=z+(0,);v=op(v,t)
        assert outcome(w)==result[v],(w,v)
        win.cache_clear();moves.cache_clear()
    print('mixed actual strips (both starting players): 1000',flush=True)
if __name__=='__main__':main()
