from verify_numeric_threshold import baseline, F, physical, number, le
from itertools import combinations,product
from random import Random
from collections import Counter

def pairs(a):
    w=len(a);d=w//3;p=[i for i,v in enumerate(a) if v]
    assert len(p)==3 and all(j-i>=2 for i,j in zip(p,p[1:]))
    ans=[]
    for i,j in combinations(p,2):
        if j-i!=2:continue
        k=next(v for v in p if v not in (i,j))
        if i//3+(w-i-3)//3!=d-1:continue
        if (i if k<i else w-i-3)>=3:ans.append((i,j,k))
    return ans

def three_formula(a):
    d=len(a)//3
    ps=pairs(a)
    if not ps:return F(3-d)-sum((F(1,2**v) for v in a if v),F(0))
    return min(F(2-d)-F(1,2**(a[i]+a[j]))-F(1,2**a[k]) for i,j,k in ps)

def main():
    stats=Counter();kinds=Counter();rng=Random(1729)
    for w in range(9,19):
        for p in combinations(range(w),3):
            if any(j-i<2 for i,j in zip(p,p[1:])):continue
            for v in product((1,2),repeat=3):
                a=[0]*w
                for i,x in zip(p,v):a[i]=x
                a=tuple(a);g=baseline(a);q=three_formula(a)
                assert g==q,(w,p,v,g,q,pairs(a));stats['all sparse three-resource cases']+=1;kinds[len(pairs(a))]+=1
    print('all sparse three-resource cases:',stats['all sparse three-resource cases'],'admissible pair counts:',dict(sorted(kinds.items())),flush=True)
    for w in range(19,31):
        for _ in range(10):
            p=sorted(rng.sample(range(w),3))
            if any(j-i<2 for i,j in zip(p,p[1:])):continue
            a=[0]*w
            for i in p:a[i]=rng.randrange(1,5)
            a=tuple(a);assert baseline(a)==three_formula(a),a;stats['long-width samples']+=1
    print('long-width samples:',stats['long-width samples'],flush=True)
    for w in range(9,15):
        for i in range(w-4):
            # Both-overlapping-pair and boundary cases with unbalanced heights.
            for a0,b,c in ((1,3,4),(4,3,1),(2,1,3),(3,1,2),(4,2,4)):
                a=[0]*w;a[i]=a0;a[i+2]=b;a[i+4]=c;a=tuple(a)
                assert baseline(a)==three_formula(a),(a,baseline(a),three_formula(a));stats['unbalanced chain cases']+=1
    print('unbalanced chain cases:',stats['unbalanced chain cases'],flush=True)
    for w in (9,10,11,12):
        for _ in range(15):
            p=sorted(rng.sample(range(w),3))
            if any(j-i<2 for i,j in zip(p,p[1:])):continue
            a=[0]*w
            for i in p:a[i]=rng.randrange(1,3)
            a=tuple(a);g=physical(tuple(3*v+1 for v in a));q=number(three_formula(a))
            assert le(g,q) and le(q,g),a;stats['physical Conway identities']+=1
    print('physical Conway identities:',stats['physical Conway identities'],flush=True)
    print('total successful cases:',sum(stats.values()),flush=True)
    print('baseline cache:',baseline.cache_info(),flush=True)
if __name__=='__main__':main()
