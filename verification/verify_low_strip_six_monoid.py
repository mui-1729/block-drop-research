"""Raw Conway checks for length-4/5 single runs and extended six-label quotient."""
from verify_low_strip_tail import G, num, add, star, X, Y, Z, eq, le, outcome, win, moves
from verify_low_strip_five_monoid import one, two
from functools import cache
from itertools import product
from random import Random

def form(L,R):return (frozenset(L),frozenset(R))
D=[form([star],[num(-j)]) for j in range(3)]
U=[form([Z,star],[num(-j)]) for j in (1,2)]
V=form([star],[num(-1),add(num(-1),star)])
W=form([X],[num(-3)])
def long(a,k,b):
    q=a//3+b//3;i=a%3;j=b%3;t=(i==2)+(j==2)
    if k==4: g=D[2] if t else U[(i+j==2)]
    elif k==5:g=V if i+j==0 else W if t==2 else D[2]
    else:raise ValueError(k)
    return add(num(-q),g)

def long_label(a,k,b):
    q=a//3+b//3;i=a%3;j=b%3;t=(i==2)+(j==2)
    if q:return 'A'
    if k==4:return 'B' if t else 'C'
    return 'A' if t==2 else 'B'

def op(a,b):
    if a=='0':return b
    if b=='0':return a
    if a=='A' or b=='A':return 'A'
    if a==b=='s':return '0'
    if a=='s':return {'B':'F','F':'B','C':'C'}[b]
    if b=='s':return op(b,a)
    return 'A'
res={'0':'P','s':'N','B':'R','F':'N','C':'N','A':'R'}
def val_out(g):
    p=le(Z,g);q=le(g,Z)
    return 'P' if p and q else 'L' if p else 'R' if q else 'N'

def main():
    c=0
    for a,b,k in product(range(8),range(8),(4,5)):
        w=(1,)*a+(2,)*k+(1,)*b
        assert eq(G(w),long(a,k,b)),(a,k,b)
        c+=1
    print('length-4/5 single-run exact values:',c,flush=True)
    atoms=[(Z,'0'),(star,'s'),(X,'F'),(Y,'F'),(num(-1),'A')]+[(d,'B') for d in D]+[(u,'C') for u in U]+[(V,'B'),(W,'A')]
    c=0
    for n in range(4):
        for xs in product(atoms,repeat=n):
            v='0';g=Z
            for h,t in xs:g=add(g,h);v=op(v,t)
            assert val_out(g)==res[v],(xs,v)
            assert val_out(add(g,star))==res[op(v,'s')],(xs,v,'star')
            c+=2
    print('extended abstract sums and star contexts:',c,flush=True)
    rng=Random(1729)
    for _ in range(1000):
        w=();v='0'
        for j in range(rng.randint(1,3)):
            a,b=rng.randrange(3),rng.randrange(3);k=rng.randrange(6)
            if k==0:z=(1,)*(a+b);t='A' if a+b>=3 else '0'
            elif k==1:
                g=rng.randrange(1,5);z=(1,)*a+(2,2)+(1,)*g+(2,2)+(1,)*b;t=two(a,g,b)
            else:
                z=(1,)*a+(2,)*k+(1,)*b;t=one(a,k,b) if k<=3 else long_label(a,k,b)
            w+=z+(0,);v=op(v,t)
        assert outcome(w)==res[v],(w,v)
        win.cache_clear();moves.cache_clear()
    print('mixed actual extended strips (both starting players): 1000',flush=True)
    for w in product(range(3),repeat=5):
        v='0'
        for run in ''.join(map(str,w)).split('0'):
            runs=[(m.start(),len(m.group())) for m in __import__('re').finditer('2{2,}',run)]
            if not runs:t='A' if len(run)>=3 else '0'
            elif len(runs)==1:
                a,k=runs[0];b=len(run)-a-k
                t=one(a,k,b) if k<=3 else long_label(a,k,b)
            else:
                a,k=runs[0];i,j=runs[1];b=len(run)-i-j;assert k==j==2
                t=two(a,i-a-k,b)
            v=op(v,t)
        assert outcome(w)==res[v],(w,v)
    print('all 5x5 low-height vectors (both starting players): 243',flush=True)
if __name__=='__main__':main()
