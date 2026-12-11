from functools import lru_cache
from itertools import product
from fractions import Fraction

nodes=[]; ids={}
def node(L=(),R=()):
    k=(tuple(sorted(set(L))),tuple(sorted(set(R))))
    if k not in ids: ids[k]=len(nodes);nodes.append(k)
    return ids[k]
zero=node();minus1=node((),(zero,))
@lru_cache(None)
def ge(x,y):
    if x==y:return True
    return not any(ge(y,r) for r in nodes[x][1]) and not any(ge(l,x) for l in nodes[y][0])
@lru_cache(None)
def add(x,y):
    if x==zero:return y
    if y==zero:return x
    L,R=nodes[x]; A,B=nodes[y]
    return node([add(l,y) for l in L]+[add(x,l) for l in A],[add(r,y) for r in R]+[add(x,r) for r in B])
@lru_cache(None)
def integer(k):
    if not k:return zero
    return node((integer(k-1),),()) if k>0 else node((),(integer(k+1),))
@lru_cache(None)
def frac(v):
    if v.denominator==1:return integer(v.numerator)
    d=Fraction(1,v.denominator)
    return node((frac(v-d),),(frac(v+d),))
@lru_cache(None)
def game(x):
    x=tuple(x)
    L=[];R=[]
    for i,v in enumerate(x):
        if v>=3:L.append(game(x[:i]+(v-3,)+x[i+1:]))
    for i in range(len(x)-1):
        v=min(x[i:i+2])
        if v>=2:
            z=game(x[:i]+(v-2,)*2+x[i+2:]);L.append(z);R.append(z)
    for i in range(len(x)-2):
        v=min(x[i:i+3])
        if v>=1:R.append(game(x[:i]+(v-1,)*3+x[i+3:]))
    return node(L,R)
def equal(x,y):return ge(x,y) and ge(y,x)

# Tail shift on actual r=0 moves.
n=0
for w in range(5):
    for A in product(range(5),repeat=w):
        for s in range(2,5):
            x=game(A+(1,)*s);y=game(A+(1,)*(s+3))
            assert equal(y,add(x,minus1)),(A,s)
            n+=1
print('tail cases',n,'nodes',len(nodes),flush=True)

@lru_cache(None)
def T(j):return node((zero if j==0 else T(j-1),),(zero,))
n=0
for m in range(1,13):
    for i in range(m):
        for h in range(2,16):
            k=h//3;p=m//3;u=i//3+(m-i-1)//3
            if p==0:val=integer(k)
            elif h%3 or u==p:val=frac(Fraction(1-p)-Fraction(1,2**k))
            else:val=add(integer(1-p),T(k-1))
            g=game((1,)*i+(h,)+(1,)*(m-i-1))
            assert equal(g,val),(m,i,h,p,u)
            n+=1
print('one-high cases',n,'nodes',len(nodes),flush=True)

n=0; prev=0
for m in range(3,9):
    for a in product(range(3),repeat=m):
        if any(a[i] and a[i+1] for i in range(m-1)):continue
        x=tuple(3*k+1 for k in a); t=sum(a);p=m//3;g=game(x)
        lower=frac(Fraction(1-p)-Fraction(1,2**t))
        cov=any(sum(a[i:i+3])==t and i//3+(m-i-3)//3==p-1 for i in range(m-2))
        assert ge(g,lower),(x,'lower')
        assert equal(g,lower)==cov,(x,'equality')
        if not cov:assert ge(g,integer(1-p)),(x,'gap')
        @lru_cache(None)
        def packing(j,weighted):
            if j+3>m:return Fraction(0)
            v=sum(a[j:j+3]); weight=Fraction(v)+(Fraction(1,2**v) if weighted else 0)
            return max(packing(j+1,weighted),weight+packing(j+3,weighted))
        Q=t-packing(0,False); upper=Fraction(t)-packing(0,True)
        assert ge(g,frac(Q-p)),(x,'packing lower')
        assert ge(frac(upper),g),(x,'packing upper')
        n+=1
        if m<=5:
            q=min(t-sum(a[i:i+3]) for i in range(m-2))
            k=t if m==3 else t-2*q
            assert equal(g,frac(Fraction(q)-Fraction(1,2**k))),x
            prev+=1
print('universal bound cases',n,'previous formula cases',prev,'nodes',len(nodes),flush=True)
