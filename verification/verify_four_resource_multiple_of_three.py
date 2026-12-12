from fractions import Fraction as F
from functools import lru_cache as C
from itertools import combinations,product
from random import Random

@C(None)
def simplest(l,r):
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
    return -simplest(-r,None if l is None else -l)

@C(None)
def baseline(a):
    if a>a[::-1]:return baseline(a[::-1])
    if len(a)<3:return F(sum(a))
    l=max((baseline(a[:i]+(v-1,)+a[i+1:]) for i,v in enumerate(a) if v),default=None)
    r=right_min(a)
    return simplest(l,r)

def right_min(a):
    return min(baseline(a[:i])+baseline(a[i+3:]) for i in range(len(a)-2))

def partition(a):return -sum((F(1,2**sum(a[i:i+3])) for i in range(0,len(a),3)),F(0))

def exceptional(p):
    return p[1]-p[0]==p[3]-p[2]==2 and 0<p[0]%3<=p[2]%3

def four_formula(a):
    w=len(a);assert w%3==0
    p=[i for i,v in enumerate(a) if v]
    assert len(p)<=4 and all(j-i>=2 for i,j in zip(p,p[1:]))
    q=partition(a)
    if len({i//3 for i in p})<=3 or not exceptional(p):return q
    s,t=sorted((a[p[0]]+a[p[1]],a[p[2]]+a[p[3]]))
    k=max(s,t-max(0,4-s))
    return min(q,F(3-w//3)-F(1,2**s)-F(1,2**k))

def right_formula(a):
    p=[i for i,v in enumerate(a) if v];assert len(p)==len({i//3 for i in p})==4
    r=partition(a)+min(F(1,2**a[i]) for i in p)
    if exceptional(p):
        s=min(a[p[0]]+a[p[1]],a[p[2]]+a[p[3]])
        r=min(r,F(3-len(a)//3)-F(1,2**s))
    return r

def run():
    n=nr=ex=changed=0
    for w in (9,12,15,18):
        c=cr=ce=cd=0
        for p in combinations(range(w),4):
            if any(j-i<2 for i,j in zip(p,p[1:])):continue
            for vals in product((1,2,3),repeat=4):
                a=[0]*w
                for i,v in zip(p,vals):a[i]=v
                a=tuple(a);g=baseline(a);q=four_formula(a)
                assert g==q,(a,g,q);c+=1
                if len({i//3 for i in p})==4:
                    assert right_min(a)==right_formula(a),(a,right_min(a),right_formula(a));cr+=1
                    if exceptional(p):ce+=1;cd+=g!=partition(a)
        n+=c;nr+=cr;ex+=ce;changed+=cd
        print('width',w,'exact',c,'right minima',cr,'exceptional',ce,'strict changes',cd,flush=True)
    print('all four-resource values',n,'right minima',nr,'exceptional',ex,'strict changes',changed,flush=True)
    rng=Random(731);n2=0
    for w in (12,15,18,21,24,30):
        cases=[p for p in combinations(range(w),4) if all(j-i>=2 for i,j in zip(p,p[1:])) and len({i//3 for i in p})==4 and exceptional(p)]
        for _ in range(12):
            p=rng.choice(cases);a=[0]*w
            for i in p:a[i]=rng.randrange(1,8)
            a=tuple(a);assert baseline(a)==four_formula(a),a;n2+=1
    print('uneven exceptional samples',n2,flush=True)
    n3=0
    for w in (9,12,15,18):
        for _ in range(35):
            a=[0]*w
            for b in rng.sample(range(w//3),3):
                for i in range(3*b,3*b+3):a[i]=rng.randrange(2)
            a=tuple(a);assert baseline(a)==partition(a),(a,baseline(a),partition(a));n3+=1
    print('three occupied aligned blocks, abstract dense tests',n3,flush=True)
    print('total cases',n+nr+n2+n3,'cache',baseline.cache_info(),flush=True)

if __name__=='__main__':run()
