from functools import lru_cache as C
from fractions import Fraction as F
from itertools import product
from random import Random
from math import ceil
from collections import Counter

@C(None)
def simple(l,r):
    if l is not None and r is not None: assert l<r,(l,r)
    if (l is None or l<0) and (r is None or r>0):return F(0)
    if l is not None and l>=0:
        k=l.numerator//l.denominator+1
        if r is None or k<r:return F(k)
        d=2
        while True:
            k=(l*d).numerator//(l*d).denominator+1
            if F(k,d)<r:return F(k,d)
            d*=2
    assert r is not None and r<=0
    return -simple(-r,None if l is None else -l)

# Independent baseline: all actual Left and Right moves, then simplest number.
@C(None)
def baseline(a):
    if a[::-1]<a:return baseline(a[::-1])
    if len(a)<3:return F(sum(a))
    left=max((baseline(a[:i]+(v-1,)+a[i+1:]) for i,v in enumerate(a) if v),default=None)
    right=min(baseline(a[:i])+baseline(a[i+3:]) for i in range(len(a)-2))
    return simple(left,right)

# Threshold algorithm: recursion on width (cuts) and birthday of tested number.
def number_opts(x):
    if x.denominator==1:
        return (x-1 if x>0 else None, x+1 if x<0 else None)
    e=F(1,x.denominator);return x-e,x+e

@C(None)
def right_bound(a):
    assert len(a)>=3
    return min(value(a[:i])+value(a[i+3:]) for i in range(len(a)-2))

@C(None)
def ge(a,x):
    if a[::-1]<a:return ge(a[::-1],x)
    if len(a)<3:return sum(a)>=x
    if right_bound(a)<=x:return False
    if x.denominator==1:return True # proved integer threshold lemma
    l,_=number_opts(x);_,lr=number_opts(l)
    if lr is not None and ge(a,lr):return True
    return any(ge(a[:i]+(v-1,)+a[i+1:],l) for i,v in enumerate(a) if v)

@C(None)
def value(a):
    if a[::-1]<a:return value(a[::-1])
    if len(a)<3:return F(sum(a))
    k=ceil(right_bound(a))-1
    D=1<<(sum(a)+len(a)//3)
    lo=k*D;hi=(k+1)*D
    while hi-lo>1:
        mid=(hi+lo)//2
        if ge(a,F(mid,D)):lo=mid
        else:hi=mid
    return F(lo,D)

def block_sums(a):return [sum(a[i:i+3]) for i in range(0,len(a),3)]
def partition(a):return -sum((F(1,2**v) for v in block_sums(a)),F(0))
def certificate(a):
    b=[1-F(1,2**v) for v in block_sums(a)]
    return sum(b)-max(b,default=0)<=1

# Upper bound by retaining only right moves inside blocks of known exact values.
def local(a):
    w=len(a);t=sum(a)
    if w<=2:return F(t)
    if w in (6,9):return partition(a)
    assert w<=5
    k=t-max(sum(a[i:i+3]) for i in range(w-2))
    return F(k)-F(1,2**(t-2*k))

def partition_bound(a):
    dp=[F(0)]
    for i in range(1,len(a)+1):
        dp.append(min(dp[i-w]+local(a[i-w:i]) for w in (1,2,3,4,5,6,9) if w<=i))
    return dp[-1]

def independent_support(a):return not any(x*y for x,y in zip(a,a[1:]))

# Independent original legal game construction (including S), for physical heights.
N=[]
@C(None)
def node(l,r):
    i=len(N);N.append((l,r));return i
def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=form()
@C(None)
def number(x):
    if not x:return z
    l,r=number_opts(x)
    return form([number(l)] if l is not None else [],[number(r)] if r is not None else [])
@C(None)
def le(g,h):return not any(le(h,v) for v in N[g][0]) and not any(le(v,g) for v in N[h][1])
@C(None)
def physical(x):
    if x[::-1]<x:return physical(x[::-1])
    l=[];r=[]
    for i,v in enumerate(x):
        if v>=3:l.append(physical(x[:i]+(v-3,)+x[i+1:]))
    for k in (2,3):
        for i in range(len(x)-k+1):
            m=min(x[i:i+k]);d=4-k
            if m>=d:
                g=physical(x[:i]+(m-d,)*k+x[i+k:]);r.append(g)
                if k==2:l.append(g)
    return form(l,r)

def verify():
    rng=Random(1729)
    count=0
    for w in (6,9):
        n=0
        for a in product(range(3),repeat=w):
            if a>a[::-1]:continue
            assert baseline(a)==partition(a),(a,baseline(a),partition(a));n+=1
        print('all-resource partition equalities width',w,':',n,flush=True);count+=n
    cert_count=0
    for w in (12,15,18,21):
        for _ in range(80):
            a=[0]*w
            # At most two occupied aligned blocks, or three with two single tokens.
            blocks=rng.sample(range(w//3),rng.choice((1,2,3)))
            for j,i in enumerate(blocks):
                a[3*i+rng.randrange(3)]=rng.randint(1,4) if j==0 else 1
            a=tuple(a)
            assert certificate(a)
            assert baseline(a)==partition(a),(a,baseline(a),partition(a));cert_count+=1
    print('arbitrary-width certificate equalities:',cert_count,flush=True)
    # Integer thresholds, Lipschitz, exact threshold solver, and partition bound.
    # Include unrestricted vectors for the abstract resource game, physical subset separately.
    pool=set()
    for w in range(3,9):
        for a in product(range(2),repeat=w):
            if a<=a[::-1]:pool.add(a)
    for w in range(3,13):
        for _ in range(25):
            a=[0]*w
            for i in rng.sample(range(w),rng.randrange(0,min(w,4)+1)):
                a[i]=rng.randrange(1,4)
            pool.add(tuple(a))
    stats=Counter()
    for a in sorted(pool,key=lambda a:(len(a),sum(a),a)):
        g=baseline(a);r=min(baseline(a[:i])+baseline(a[i+3:]) for i in range(len(a)-2))
        assert g.numerator//g.denominator==ceil(r)-1,(a,g,r);stats['integer floor']+=1
        assert value(a)==g,(a,g,value(a));stats['exact threshold solver']+=1
        for x in (g-F(1,16),g,g+F(1,16),F(-1,2),F(1,2)):
            assert ge(a,x)==(g>=x),(a,g,x,ge(a,x));stats['threshold comparison']+=1
        for i in range(len(a)):
            b=a[:i]+(a[i]+1,)+a[i+1:]
            assert g<baseline(b)<=g+1,(a,i,g,baseline(b));stats['Lipschitz']+=1
        assert g<=partition_bound(a),(a,g,partition_bound(a));stats['partition upper bound']+=1
    print('threshold and bound checks:',dict(stats),'positions:',len(pool),flush=True)
    count_physical=0
    for w in (6,9):
        for _ in range(80):
            a=[]
            for i in range(w):a.append(0 if i and a[-1] else rng.randrange(3))
            a=tuple(a);h=tuple(3*v+1 for v in a)
            q=number(partition(a));g=physical(h)
            assert le(g,q) and le(q,g),(h,partition(a));count_physical+=1
    print('physical Conway equalities:',count_physical,flush=True)
    for k in (3,4,5):
        a=(0,1,0,1,0,0,0,k,0,k,0,0)
        g=baseline(a);p=partition_bound(a)
        assert g<p<partition(a),(k,g,p,partition(a))
        assert value(a)==g
        print('strict partition bound witness:',k,g,p,partition(a),flush=True)
    print('total successful cases:',count+cert_count+sum(stats.values())+count_physical+3,flush=True)
    print('caches baseline:',baseline.cache_info(),'threshold:',ge.cache_info(),'value:',value.cache_info(),flush=True)

if __name__=='__main__':verify()
