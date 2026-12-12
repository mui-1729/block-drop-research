from verify_numeric_threshold import baseline, F, physical, number, le, partition_bound, independent_support
from functools import lru_cache as C
from itertools import product, combinations
from random import Random
from collections import Counter

def labels_for(a, mode):
    if mode=='single':return tuple(range(len(a)))
    if mode=='merged':return (0,)*len(a)
    lab=[];last=-99;group=-1
    for i,x in enumerate(a):
        if x:
            if i-last>2:group+=1
            last=i
        lab.append(group if x else -1)
    return tuple(lab)

def weighted_matching(a,labels):
    dp=[0]*(len(a)+1)
    for i in range(1,len(a)+1):
        dp[i]=dp[i-1]
        if i>=3:
            k=len({labels[j] for j in range(i-3,i) if a[j]})
            dp[i]=max(dp[i],dp[i-3]+max(1,k))
    return dp[-1]

def bound(a,labels):
    totals={}
    for v,k in zip(a,labels):
        if v:totals[k]=totals.get(k,0)+v
    return sum((1-F(1,2**v) for v in totals.values()),F(0))-weighted_matching(a,labels)

def cover_count(a,labels):
    # Each positive group must be covered whole by one selected triple.
    sets={}
    for i,v in enumerate(a):
        if v:sets.setdefault(labels[i],set()).add(i)
    dp=[-10**9]*(len(a)+1);dp[0]=0
    for i in range(1,len(a)+1):
        if not a[i-1]:dp[i]=dp[i-1]
        if i>=3:
            edge=set(range(i-3,i))
            if all(not(s&edge) or s<=edge for s in sets.values()) and sum(bool(s&edge) for s in sets.values())<=1:
                dp[i]=max(dp[i],dp[i-3]+1)
    return dp[-1]

def joint_max(w,i,j):
    d=w//3
    return any(l<=i<l+3 and l<=j<l+3 and l//3+(w-l-3)//3==d-1 for l in range(w-2))

def two_formula(a):
    w=len(a);d=w//3
    assert d>=2
    p=[i for i,v in enumerate(a) if v]
    assert len(p)==2
    i,j=p;x,y=a[i],a[j]
    if joint_max(w,i,j):return F(1-d)-F(1,2**(x+y))
    return F(2-d)-F(1,2**x)-F(1,2**y)

def main():
    rng=Random(620);stats=Counter();kinds=Counter()
    for w in range(6,19):
        for i,j in combinations(range(w),2):
            for x,y in ((1,1),(1,2),(2,1),(2,2),(3,1),(1,3)):
                a=[0]*w;a[i]=x;a[j]=y;a=tuple(a)
                g=baseline(a);v=two_formula(a)
                assert g==v,(a,g,v)
                lab=labels_for(a,'merged' if joint_max(w,i,j) else 'single')
                assert weighted_matching(a,lab)==w//3 and cover_count(a,lab)==w//3
                assert bound(a,lab)==g
                kinds['joint' if joint_max(w,i,j) else 'separate']+=1
                stats['two-resource exact formulas']+=1
    print('two-resource exact formulas:',stats['two-resource exact formulas'],dict(kinds),flush=True)
    for w in range(19,33):
        for _ in range(8):
            i,j=sorted(rng.sample(range(w),2));a=[0]*w
            a[i]=rng.randrange(1,6);a[j]=rng.randrange(1,6);a=tuple(a)
            assert baseline(a)==two_formula(a),a;stats['long-width exact samples']+=1
    print('long-width exact samples:',stats['long-width exact samples'],flush=True)
    pool=set()
    for w in range(3,10):
        for a in product(range(2),repeat=w):
            if a<=a[::-1]:pool.add(a)
    for w in range(3,19):
        for _ in range(30):
            a=[0]*w
            for i in rng.sample(range(w),rng.randrange(0,min(w,5)+1)):a[i]=rng.randrange(1,3)
            pool.add(tuple(a))
    for a in sorted(pool,key=lambda a:(len(a),sum(a),a)):
        g=baseline(a)
        for mode in ('single','merged','cluster','random'):
            labels=labels_for(a,mode) if mode!='random' else tuple(rng.randrange(3) for _ in a)
            b=bound(a,labels)
            assert b<=g,(a,labels,b,g);stats['general group lower bounds']+=1
            if weighted_matching(a,labels)==len(a)//3 and cover_count(a,labels)==len(a)//3:
                assert b==g,(a,labels,b,g);stats['exact certificate instances']+=1
        assert g<=partition_bound(a);stats['block upper bounds']+=1
    print('general group lower bounds:',stats['general group lower bounds'],'exact certificate instances:',stats['exact certificate instances'],'block upper bounds:',stats['block upper bounds'],'positions:',len(pool),flush=True)
    for w in (6,7,8,9,10,11,12):
        for _ in range(12):
            i,j=sorted(rng.sample(range(w),2))
            if j-i==1:continue
            a=[0]*w;a[i]=rng.randrange(1,4);a[j]=rng.randrange(1,4);a=tuple(a)
            h=tuple(3*v+1 for v in a);v=number(two_formula(a));g=physical(h)
            assert le(g,v) and le(v,g),h;stats['physical exact Conway equalities']+=1
    print('physical exact Conway equalities:',stats['physical exact Conway equalities'],flush=True)
    print('total successful cases:',sum(stats.values()),flush=True)
    print('baseline cache:',baseline.cache_info(),flush=True)
if __name__=='__main__':main()
